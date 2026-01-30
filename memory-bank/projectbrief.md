# Archive Platform - Projet DevSecOps

## Vue d'ensemble

Archive Platform est une application web éducative de stockage de fichiers, similaire à Google Drive, conçue spécifiquement pour la formation en sécurité informatique. Elle intègre de manière intentionnelle diverses vulnérabilités de sécurité pour permettre aux étudiants et professionnels de la sécurité de les identifier, comprendre leurs impacts, et apprendre à les corriger.

L'objectif réel du projet n'est pas de développer ou de corriger l'application elle-même, mais de mettre en place une pipeline CI/CD complète sur GitHub Actions. Cette pipeline intègre une série de tests de sécurité en chaîne qui s'exécutent automatiquement à chaque push ou pull request, permettant de démontrer des compétences en DevSecOps.

## Objectifs principaux

L'objectif principal est de créer une pipeline DevSecOps démontrant la capacité à intégrer plusieurs outils de sécurité de manière séquentielle et coordonnée. Cette pipeline doit permettre de détecter automatiquement les vulnérabilités à chaque modification du code, d'envoyer des notifications en temps réel via Slack, et de bloquer les builds en cas de problèmes critiques détectés.

Les objectifs secondaires incluent la documentation complète des vulnérabilités présentes dans l'application, la mise en place d'outils de détection automatisée pour chaque type de vulnérabilité, et la création d'un système de notification efficace pour informer les développeurs des résultats des tests.

## Périmètre du projet

Le périmètre de ce projet DevSecOps comprend plusieurs éléments essentiels. Premièrement, l'application Archive Platform elle-même, qui sert de cible pour les tests de sécurité et contient des vulnérabilités intentionnelles documentées. Deuxièmement, la pipeline CI/CD sur GitHub Actions qui orchestre l'exécution des différents outils de sécurité de manière séquentielle. Troisièmement, les outils de sécurité intégrés comprenant la détection de secrets, l'analyse des composants logiciels, l'analyse statique du code, l'analyse des conteneurs, et les tests de sécurité dynamiques.

Le périmètre n'inclut pas la correction des vulnérabilités de l'application, car celle-ci est destinée à des fins éducatives et doit conserver ses vulnérabilités pour servir de cible de test. Il n'inclut pas non plus le déploiement en production de l'application elle-même, mais uniquement l'exécution des tests de sécurité.

## Critères de succès

La pipeline est considérée comme fonctionnelle lorsque tous les tests de sécurité s'exécutent correctement et dans l'ordre prévu, les résultats sont enregistrés et accessibles, les notifications Slack sont envoyées automatiquement, et les échecs critiques bloquent le processus de manière appropriée.

