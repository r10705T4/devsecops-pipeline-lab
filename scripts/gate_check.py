#!/usr/bin/env python3
"""
Gate Check & Slack Notification Script
Analyse les rapports de sécurité et décide du déploiement
"""

import json
import os
import sys
import requests
from typing import Dict, List, Optional, Tuple

def load_json_file(file_path: str) -> Optional[Dict]:
    """Charge un fichier JSON de résultats"""
    try:
        if not os.path.exists(file_path):
            print(f"⚠️ Fichier {file_path} introuvable")
            return None
        with open(file_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"⚠️ Erreur lors du chargement de {file_path}: {e}")
        return None

def parse_snyk_sca(results: Optional[Dict]) -> Dict[str, int]:
    """Extrait les vulnérabilités SCA (Software Composition Analysis)"""
    counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
    
    if not results:
        return counts
    
    vulnerabilities = []
    
    # Le format peut être une liste ou un dictionnaire
    if isinstance(results, list):
        for item in results:
            vulns = item.get('vulnerabilities', [])
            vulnerabilities.extend(vulns)
    elif isinstance(results, dict):
        vulns = results.get('vulnerabilities', [])
        vulnerabilities.extend(vulns)
    
    for vuln in vulnerabilities:
        severity = vuln.get('severity', 'low').lower()
        if severity in counts:
            counts[severity] += 1
    
    return counts

def parse_snyk_sast(results: Optional[Dict]) -> Dict[str, int]:
    """Extrait les vulnérabilités SAST (Static Application Security Testing)"""
    counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
    
    if not results:
        return counts
    
    # Format SARIF
    runs = results.get('runs', [])
    if not runs:
        return counts
    
    results_list = runs[0].get('results', [])
    
    for issue in results_list:
        level = issue.get('level', 'note')
        # Mapping SARIF level -> severity
        if level == 'error':
            counts['high'] += 1
        elif level == 'warning':
            counts['medium'] += 1
        elif level == 'note':
            counts['low'] += 1
    
    return counts

def parse_snyk_container(results: Optional[Dict]) -> Dict[str, int]:
    """Extrait les vulnérabilités Container (même format que SCA)"""
    return parse_snyk_sca(results)

def parse_zap_report(results: Optional[Dict]) -> Dict[str, int]:
    """Extrait les alertes ZAP (DAST)"""
    counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
    
    if not results:
        return counts
    
    # Format ZAP JSON
    site = results.get('site', [])
    if not site:
        return counts
    
    # ZAP peut avoir plusieurs sites, on agrège tout
    for s in site:
        alerts = s.get('alerts', [])
        for alert in alerts:
            risk = alert.get('riskdesc', 'Informational').split()[0].lower()
            if risk == 'critical':
                counts['critical'] += 1
            elif risk == 'high':
                counts['high'] += 1
            elif risk == 'medium':
                counts['medium'] += 1
            elif risk == 'low':
                counts['low'] += 1
    
    return counts

def parse_gitleaks_sarif(file_path: str) -> Tuple[str, int]:
    """Parse le fichier SARIF de Gitleaks et retourne le statut + nombre de secrets"""
    try:
        if not os.path.exists(file_path):
            print(f"⚠️ Fichier Gitleaks SARIF non trouvé: {file_path}")
            return 'success', 0
            
        with open(file_path, 'r') as f:
            sarif = json.load(f)
        
        runs = sarif.get('runs', [])
        if not runs:
            return 'success', 0
        
        results = runs[0].get('results', [])
        detections = len(results)
        
        if detections > 0:
            return 'failed', detections
        return 'success', 0
        
    except Exception as e:
        print(f"⚠️ Erreur parsing Gitleaks SARIF: {e}")
        return 'success', 0

def evaluate_deployment_gate(
    sca_counts: Dict[str, int],
    sast_counts: Dict[str, int],
    container_counts: Dict[str, int],
    zap_counts: Dict[str, int],
    gitleaks_status: str,
    gitleaks_count: int
) -> Tuple[bool, str, Dict[str, int]]:
    """
    Évalue si le déploiement est autorisé
    Règle : Bloquer si Critical/High/Medium > 0 ou si des secrets sont détectés
    """
    
    # Agréger tous les comptages
    total_counts = {
        'critical': sca_counts['critical'] + sast_counts['critical'] + container_counts['critical'] + zap_counts['critical'],
        'high': sca_counts['high'] + sast_counts['high'] + container_counts['high'] + zap_counts['high'],
        'medium': sca_counts['medium'] + sast_counts['medium'] + container_counts['medium'] + zap_counts['medium'],
        'low': sca_counts['low'] + sast_counts['low'] + container_counts['low'] + zap_counts['low']
    }
    
    # Vérifier Gitleaks (secrets détectés = bloquer immédiatement)
    if gitleaks_status == 'failed' or gitleaks_count > 0:
        return False, f"⛔ DÉPLOIEMENT BLOQUÉ: {gitleaks_count} secret(s) détecté(s) par Gitleaks", total_counts
    
    # Vérifier les vulnérabilités > LOW
    if total_counts['critical'] > 0:
        return False, f"⛔ DÉPLOIEMENT BLOQUÉ: {total_counts['critical']} vulnérabilité(s) CRITICAL détectée(s)", total_counts
    
    if total_counts['high'] > 0:
        return False, f"⛔ DÉPLOIEMENT BLOQUÉ: {total_counts['high']} vulnérabilité(s) HIGH détectée(s)", total_counts
    
    if total_counts['medium'] > 0:
        return False, f"⛔ DÉPLOIEMENT BLOQUÉ: {total_counts['medium']} vulnérabilité(s) MEDIUM détectée(s)", total_counts
    
    # Si on arrive ici, c'est qu'on a uniquement des LOW ou aucune vulnérabilité
    if total_counts['low'] > 0:
        return True, f"✅ DÉPLOIEMENT AUTORISÉ: {total_counts['low']} vulnérabilité(s) LOW détectée(s) - Acceptable pour la pré-prod", total_counts
    else:
        return True, "✅ DÉPLOIEMENT AUTORISÉ: Aucune vulnérabilité détectée", total_counts

def send_slack_notification(
    webhook_url: str,
    can_deploy: bool,
    message: str,
    total_counts: Dict[str, int],
    sca_counts: Dict[str, int],
    sast_counts: Dict[str, int],
    container_counts: Dict[str, int],
    zap_counts: Dict[str, int],
    gitleaks_status: str,
    gitleaks_count: int
) -> bool:
    """Envoie une notification Slack avec les résultats"""
    
    # Déterminer l'icône et le statut
    if not can_deploy:
        status_icon = "⛔"
        status_text = "DÉPLOIEMENT BLOQUÉ"
    elif total_counts['low'] > 0:
        status_icon = "⚠️"
        status_text = "DÉPLOIEMENT AUTORISÉ (LOW ONLY)"
    else:
        status_icon = "✅"
        status_text = "DÉPLOIEMENT AUTORISÉ"
    
    total_issues = sum(total_counts.values())
    
    # Construction du message Slack avec blocks
    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": f"{status_icon} Security Gate Check - {status_text}",
                "emoji": True
            }
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Repository:*\n{os.getenv('GITHUB_REPOSITORY', 'N/A')}"},
                {"type": "mrkdwn", "text": f"*Branch:*\n`{os.getenv('GITHUB_REF_NAME', 'N/A')}`"},
                {"type": "mrkdwn", "text": f"*Author:*\n{os.getenv('GITHUB_ACTOR', 'N/A')}"},
                {"type": "mrkdwn", "text": f"*Total Issues:*\n{total_issues + gitleaks_count}"}
            ]
        },
        {"type": "divider"},
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": "*📊 Résumé Global des Vulnérabilités*"}
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"🔴 *Critical:* {total_counts['critical']}"},
                {"type": "mrkdwn", "text": f"🟠 *High:* {total_counts['high']}"},
                {"type": "mrkdwn", "text": f"🟡 *Medium:* {total_counts['medium']}"},
                {"type": "mrkdwn", "text": f"🔵 *Low:* {total_counts['low']}"}
            ]
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"🔐 *SAST:* {sum(sast_counts.values())} issues"},
                {"type": "mrkdwn", "text": f"📦 *SCA:* {sum(sca_counts.values())} issues"},
                {"type": "mrkdwn", "text": f"🐳 *Container:* {sum(container_counts.values())} issues"},
                {"type": "mrkdwn", "text": f"🌐 *DAST (ZAP):* {sum(zap_counts.values())} alerts"},
                {"type": "mrkdwn", "text": f"🔑 *Secrets:* {gitleaks_count} détectés ({gitleaks_status})"}
            ]
        },
        {"type": "divider"},
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"*🚦 Décision de Déploiement*\n{message}"}
        }
    ]
    
    # Ajouter les recommandations si nécessaire
    if total_counts['critical'] > 0 or total_counts['high'] > 0 or total_counts['medium'] > 0 or gitleaks_count > 0:
        recommendations = []
        if gitleaks_count > 0:
            recommendations.append("• 🔑 *SECRETS:* Révoquer et renouveler immédiatement les secrets exposés")
        if total_counts['critical'] > 0:
            recommendations.append("• 🔴 *CRITICAL:* Corriger immédiatement avant tout déploiement")
        if total_counts['high'] > 0:
            recommendations.append("• 🟠 *HIGH:* Priorité élevée - Corriger avant la mise en production")
        if total_counts['medium'] > 0:
            recommendations.append("• 🟡 *MEDIUM:* Planifier la correction dans le sprint")
        
        blocks.append({"type": "divider"})
        blocks.append({
            "type": "section",
            "text": {"type": "mrkdwn", "text": "*🎯 Recommandations:*\n" + "\n".join(recommendations)}
        })
    
    # Ajouter le lien vers le rapport
    run_url = f"{os.getenv('GITHUB_SERVER_URL', 'https://github.com')}/{os.getenv('GITHUB_REPOSITORY')}/actions/runs/{os.getenv('GITHUB_RUN_ID')}"
    blocks.append({"type": "divider"})
    blocks.append({
        "type": "section",
        "text": {"type": "mrkdwn", "text": f"<{run_url}|📊 Voir le rapport complet sur GitHub Actions>"}
    })
    
    # Envoi
    payload = {
        "blocks": blocks,
        "text": f"Security Gate: {status_text} - {total_issues + gitleaks_count} issues detected"
    }
    
    try:
        response = requests.post(webhook_url, json=payload, headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            print("✅ Notification Slack envoyée avec succès")
            return True
        else:
            print(f"❌ Erreur Slack: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Exception lors de l'envoi Slack: {e}")
        return False

def set_github_outputs(can_deploy: bool, total_counts: Dict[str, int], gitleaks_count: int = 0):
    """Définit les outputs pour le job GitHub suivant"""
    
    github_output = os.getenv('GITHUB_OUTPUT')
    if github_output:
        with open(github_output, 'a') as f:
            f.write(f"can_deploy={'true' if can_deploy else 'false'}\n")
            f.write(f"critical_count={total_counts['critical']}\n")
            f.write(f"high_count={total_counts['high']}\n")
            f.write(f"medium_count={total_counts['medium']}\n")
            f.write(f"low_count={total_counts['low']}\n")
            f.write(f"gitleaks_count={gitleaks_count}\n")
            f.write(f"total_count={sum(total_counts.values()) + gitleaks_count}\n")
        
        print("\n📤 Outputs GitHub définis:")
        print(f"   - can_deploy: {'true' if can_deploy else 'false'}")
        print(f"   - gitleaks_count: {gitleaks_count}")
        print(f"   - total_count: {sum(total_counts.values()) + gitleaks_count}")

def main():
    """Fonction principale"""
    
    print("🔍 Gate Check - Analyse des rapports de sécurité\n")
    
    # Vérifier la présence du webhook Slack
    webhook_url = os.getenv('SLACK_WEBHOOK_URL')
    if not webhook_url:
        print("❌ SLACK_WEBHOOK_URL non défini")
        sys.exit(1)
    
    # Charger tous les rapports
    print("📂 Chargement des rapports...")
    
    sca_results = load_json_file('snyk-sca-results.json')
    sast_results = load_json_file('snyk-sast-results.json')
    container_results = load_json_file('snyk-docker-results.json')
    zap_results = load_json_file('./zap-report/report_json.json')
    
    # Parser Gitleaks SARIF
    gitleaks_status, gitleaks_count = parse_gitleaks_sarif('./gitleaks-report/gitleaks-results.sarif')
    print(f"   - Gitleaks (SARIF): status={gitleaks_status}, count={gitleaks_count}")
    
    # Récupérer les variables d'environnement (fallback/override)
    gitleaks_status_env = os.getenv('GITLEAKS_STATUS', gitleaks_status)
    gitleaks_count_env = int(os.getenv('GITLEAKS_COUNT', gitleaks_count))
    
    # Parser chaque rapport
    print("\n📊 Analyse des vulnérabilités...")
    
    sca_counts = parse_snyk_sca(sca_results)
    print(f"   - SCA: {sca_counts}")
    
    sast_counts = parse_snyk_sast(sast_results)
    print(f"   - SAST: {sast_counts}")
    
    container_counts = parse_snyk_container(container_results)
    print(f"   - Container: {container_counts}")
    
    zap_counts = parse_zap_report(zap_results)
    print(f"   - ZAP: {zap_counts}")
    
    # Évaluer le gate
    print("\n🚦 Évaluation du Quality Gate...")
    can_deploy, message, total_counts = evaluate_deployment_gate(
        sca_counts, sast_counts, container_counts, zap_counts, 
        gitleaks_status_env, gitleaks_count_env
    )
    
    print(f"   {message}")
    
    # Envoyer notification Slack
    print("\n📤 Envoi de la notification Slack...")
    slack_success = send_slack_notification(
        webhook_url, can_deploy, message, total_counts,
        sca_counts, sast_counts, container_counts, zap_counts,
        gitleaks_status_env, gitleaks_count_env
    )
    
    if not slack_success:
        print("⚠️ Échec de l'envoi Slack, mais continuation...")
    
    # Définir les outputs GitHub
    set_github_outputs(can_deploy, total_counts, gitleaks_count_env)
    
    # Exit code selon le résultat
    if can_deploy:
        print("\n✅ Gate Check terminé - Déploiement autorisé")
        sys.exit(0)
    else:
        print("\n⛔ Gate Check terminé - Déploiement bloqué")
        sys.exit(0)

if __name__ == "__main__":
    main()
