# Contexte du produit - Archive Platform

## Problème résolu

Le développement sécurisé d'applications web est devenu un enjeu majeur dans l'industrie informatique. De nombreuses équipes de développement ne disposent pas des compétences ou des outils nécessaires pour identifier et corriger les vulnérabilités de sécurité dans leurs applications. Ce projet répond à ce besoin en fournissant un environnement d'apprentissage concret et une infrastructure DevSecOps automatisée.

L'application Archive Platform simule une plateforme de stockage de fichiers réelle, ce qui la rend pertinente pour l'apprentissage car elle intègre les fonctionnalités typiques d'une application web moderne : authentification, gestion de fichiers, organisation en dossiers, recherche, et interface utilisateur adaptative. Cette authenticité fonctionnelle rend l'apprentissage plus efficace car les compétences acquises sont directement applicables aux applications réelles.

## Pourquoi cette application spécifique

Une plateforme de stockage de fichiers est particulièrement adaptée pour démontrer les vulnérabilités de sécurité web car elle implique de nombreuses interactions utilisateur qui sont traditionnellement sources de failles : upload de fichiers, download de ressources, gestion des métadonnées, et organisation de contenus utilisateur. Ces fonctionnalités couvrent un spectre large de vulnérabilités courantes.

La décision de conserver les vulnérabilités intentionnelles plutôt que de les corriger est stratégique. Elle permet aux utilisateurs de la pipeline de voir les vulnérabilités être détectées de manière répétitive, de comprendre comment les outils de sécurité les identifient, et de développer une expertise dans l'interprétation des rapports de vulnérabilités.

## Fonctionnalités de l'application

L'application propose un système complet de gestion de fichiers comprenant l'inscription et la connexion des utilisateurs, l'upload de fichiers avec support du glisser-déposer, la création et l'organisation de dossiers, un système d'étiquetage pour catégoriser les contenus, une fonctionnalité de recherche en temps réel, et un thème adaptatif permettant de basculer entre le mode clair et le mode sombre.

Ces fonctionnalités génèrent des points d'entrée utilisateur multiples qui sont autant d'opportunités pour introduire et démontrer des vulnérabilités de sécurité. Par exemple, l'upload de fichiers est vulnérable au path traversal, la recherche est vulnérable à l'injection SQL, et l'affichage des noms de fichiers et dossiers est vulnérable au XSS.

## Architecture de sécurité

L'application utilise une architecture simple mais représentative : un serveur Flask avec une base de données SQLite, des templates Jinja2 pour le rendu HTML, et des fichiers statiques pour les ressources CSS et JavaScript. Cette stack technologique est largement utilisée et bien documentée, ce qui la rend idéale pour l'apprentissage.

L'architecture de sécurité de l'application est délibérément faible pour des raisons éducatives. Les mots de passe sont hashés avec MD5, les requêtes SQL ne sont pas paramétrées, les entrées utilisateur ne sont pas correctement validées, et les secrets sont codés en dur dans le code source. Ces choix architecturaux créent un environnement riche pour la détection de vulnérabilités.

