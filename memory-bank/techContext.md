# Technologies et environnement technique

## Stack applicative

L'application Archive Platform est développée avec les technologies suivantes, délibérément choisies pour leur simplicité et leur pertinence éducative.

Le langage principal est Python 3.8 ou supérieur, un langage largement utilisé dans le développement web et reconnu pour sa facilité d'apprentissage. Le framework web est Flask 2.0.3, une version spécifique choisie pour ses vulnérabilités connues et documentées. Cette version contient des failles documentées qui sont exploitées dans le cadre pédagogique.

Le système de templates est Jinja2 3.0.3, intégré à Flask et utilisé pour générer les pages HTML. Jinja2 offre des fonctionnalités puissantes mais potentiellement dangereuses si utilisées incorrectement, comme le filtre |safe qui désactive l'échappement HTML. La base de données est SQLite, stockée dans un fichier database.db local, ce qui simplifie le déploiement et l'exemple sans nécessiter un serveur de base de données externe.

Les ressources frontend comprennent HTML5 pour la structure des pages, CSS3 avec variables CSS pour le theming et le responsive design, et JavaScript vanilla pour les interactions dynamiques. Aucun framework JavaScript lourd n'est utilisé, ce qui simplifie l'analyse et la compréhension du code côté client.

## Outils de sécurité de la pipeline

La pipeline CI/CD utilise plusieurs outils de sécurité spécialisés, chacun couvrant un aspect spécifique de l'analyse de sécurité.

Pour la détection de secrets, Gitleaks est utilisé. C'est un outil puissant et largement adopté qui scanne les dépôts Git à la recherche de secrets codés en dur. Il est configuré comme une action GitHub officielle et s'intègre parfaitement à la pipeline. Gitleaks utilise une base de données de patterns de secrets connus et peut être personnalisé pour détecter des patterns spécifiques à l'organisation.

Pour l'analyse SCA (Software Component Analysis), Snyk est utilisé. Snyk maintient une base de données exhaustive de vulnérabilités dans les dépendances open source et peut identifier les packages obsolètes ou contenant des CVE connus. Il analyse le fichier requirements.txt et signale les packages problématiques avec leur sévérité et les corrections disponibles.

Pour l'analyse SAST (Static Application Security Testing), Snyk Code est utilisé. Cet outil analyse le code source pour identifier les vulnérabilités de sécurité sans exécuter l'application. Il peut détecter des patterns comme l'injection SQL, le XSS, les références directes à des objets non sécurisées, et d'autres faiblesses de codage courantes.

Pour l'analyse des conteneurs, Snyk Container est utilisé en complément de l'analyse SCA. Il scanne l'image Docker pour identifier les vulnérabilités dans le système d'exploitation de base et les packages système, pas seulement les dépendances Python.

Pour les tests dynamiques, OWASP ZAP (Zed Attack Proxy) est utilisé. C'est un outil de test de sécurité open source largement adopté qui peut effectuer des scans actifs et passifs d'applications web. Le scan de base line est utilisé pour une vérification rapide, mais peut être étendu vers un scan complet pour une analyse plus approfondie.

## Configuration de l'environnement

L'environnement de développement local nécessite Python 3.8+, pip pour la gestion des paquets Python, et optionnellement Docker pour le déploiement en conteneur. Les dépendances sont installées via pip depuis le fichier requirements.txt qui contient des versions intentionnellement obsolètes et vulnérables.

L'environnement CI/CD utilise GitHub Actions sur des runners Ubuntu latest. Docker est installé pour permettre la construction et le test des conteneurs. L'environnement Python est configuré avec un virtual environment isolé pour chaque exécution.

Les secrets nécessaires au fonctionnement de la pipeline incluent le SNYK_TOKEN pour l'authentification auprès de Snyk et le SLACK_WEBHOOK_URL pour l'envoi des notifications vers Slack. La pipeline utilise un format minimaliste où les images Docker sont construites et scannées localement sans publication sur GitHub Container Registry. Le script `scripts/fork_script.sh` automatise la configuration de ces secrets pour les nouveaux contributeurs.

## Documentation et Ressources Techniques
L'ensemble des choix techniques et des guides opérationnels est centralisé dans :
- `README.md` : Guide d'accueil et exécution locale.
- `docs/WORKFLOW.md` : Architecture détaillée de la pipeline et guides de configuration.
- `docs/VULNERABILITIES.md` : Catalogue des failles applicatives.
- `docs/SECURITY_TESTS.md` : Guide d'exploitation manuelle.

## Architecture de la pipeline
La pipeline CI/CD adopte une architecture moderne à deux jobs distincts. Le premier job, security_tests, exécute séquentiellement tous les tests de sécurité (SCA, Secret Detection, SAST, Container, DAST) avec l'option continue-on-error pour garantir l'exécution complète de tous les scans. À la fin de ce job, un script Python gate_check.py analyse tous les rapports générés, applique la logique de Quality Gate (bloquer si vulnérabilités > LOW), envoie une notification Slack consolidée avec le résumé complet, et définit des outputs pour le job suivant. Le deuxième job, deploy_to_preprod, dépend du premier et s'exécute uniquement si le Quality Gate est validé (can_deploy=true), permettant un déploiement conditionnel en pré-production.

## Conteneurisation

L'application est conteneurisée via un Dockerfile qui installe les dépendances, copie le code de l'application, et configure l'environnement d'exécution. Cette conteneurisation permet un déploiement reproductible et facilite l'analyse de sécurité du conteneur lui-même.

Le fichier docker-compose.yml simplifie le déploiement en définissant le service de l'application, les volumes pour la persistance des données, et les ports exposés. Cette configuration est utilisée à la fois pour le développement local et pour les tests dans la pipeline CI/CD.

