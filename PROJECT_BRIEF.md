# Belgian Railway Performance Analytics
## Cahier des charges métier et fonctionnel — v0.1

Ce document conserve le cadrage initial de M0. Les [résultats annuels](docs/analysis/2025_PERFORMANCE.md) et le [journal des décisions](DECISIONS.md) présentent le périmètre effectivement réalisé.

## 1. Contexte
Étude de cas indépendante de business intelligence, réalisée pour un portfolio visant un poste de BI Analyst. Ce projet n'est ni mandaté ni approuvé par Infrabel ou la SNCB. Il utilise des données publiques du réseau ferroviaire belge.

## 2. Problématique
Comment identifier les relations, points d'arrêt et périodes à investiguer en priorité afin d'améliorer la ponctualité et la fiabilité du service ferroviaire belge ?

## 3. Utilisateurs cibles fictifs
- Direction des opérations : suivre la tendance, comparer les périodes et prioriser les actions.
- Analyste performance : diagnostiquer les écarts par relation, point de mesure et plage horaire.
- Responsable qualité de service : suivre ponctualité, retards et suppressions selon les périmètres disponibles.

## 4. Questions métier
1. Comment évoluent la ponctualité officielle et les suppressions au fil du temps ?
2. Quelles relations ou gares présentent un taux d'arrivées observées tardives élevé, en tenant compte du volume observé ?
3. Quelles plages horaires et quels jours concentrent ces difficultés ?
4. Les retards observés se résorbent-ils ou s'accumulent-ils le long des circulations reconstituées ?
5. Quelles catégories de responsabilité contribuent aux pertes de ponctualité à l'échelle mensuelle ?
6. Quelles actions d'investigation et indicateurs de suivi proposer, avec une estimation conditionnelle si utile ?

## 5. Périmètre
MVP : quelques journées puis un mois historique à profiler (janvier 2025 proposé, sous réserve de disponibilité). Données brutes de ponctualité, référentiel de points d'arrêt et statistiques nationales de ponctualité. Premier rapport simple mais fonctionnel.
Extension : année 2025, puis période 2026 disponible, suppressions et attribution mensuelle, ingestion J-1, rapport final à trois pages.
Hors périmètre : prédiction ML, temps réel, identification individuelle des voyageurs, satisfaction client non mesurée, coûts non disponibles, estimation causale sans preuve, exploitation opérationnelle réelle.

## 6. Exigences fonctionnelles
- Télécharger et conserver les fichiers bruts sans modifier leur contenu ; enregistrer la source, date d'extraction, période couverte, nombre de lignes si connu et empreinte de fichier.
- Charger les données sans doublons artificiels lors d'une relance ; conserver les erreurs et détecter les jours manquants.
- Nettoyer les types, dates/heures et identifiants en conservant la traçabilité ; différencier une valeur inconnue de zéro, et conserver les retards négatifs bruts.
- Modéliser des faits à granularité explicite et des dimensions communes. Ne jamais joindre des faits mensuels à des observations d'arrêt en multipliant leurs mesures.
- Proposer un dictionnaire KPI, des tests de qualité et une réconciliation sur périmètre compatible.
- Restituer sur trois pages : Executive Overview, Network Performance, Operational Improvement.
- Produire une note d'une page avec 3 à 4 constats vérifiés, recommandations, limites et indicateurs de suivi.

## 7. Exigences non fonctionnelles
Reproductibilité sur Windows, scripts paramétrables, documentation des commandes, versions de dépendances maîtrisées, secrets hors Git, données volumineuses hors Git. Tests rapides sur échantillons, erreurs explicites, chargements idempotents. Interface Power BI claire, accessible, unités et périodes visibles.

## 8. Critères d'acceptation
- Un autre utilisateur peut reproduire le MVP à partir du dépôt et des instructions.
- Deux exécutions du même lot donnent le même résultat et ne doublent pas les observations.
- Les observations rejetées sont expliquées et les lots attendus/manquants sont visibles.
- Les tests dbt réussissent sur le périmètre validé ; aucune règle métier n'est masquée pour simplement faire passer un test.
- Les KPI distinguent arrêts observés, circulations reconstituées et indicateurs officiels ; les mesures mensuelles ne sont pas filtrées par une gare si leur granularité ne le permet pas.
- Les valeurs du rapport sont vérifiées par requêtes SQL indépendantes.
- La simulation éventuelle est explicitement hypothétique, jamais assimilée à une prévision.
- Le dépôt final comporte code, tests, documentation, instructions, captures, note métier et vidéo.

## 9. Architecture cible
Fichiers/API publics → Python → fichiers bruts archivés → PostgreSQL (raw, staging, mart) → dbt/SQL → Power BI (mesures DAX explicites).
Git + GitHub Actions pour la gestion de versions, la CI puis l'automatisation.
Local d'abord ; hébergement et actualisation Power BI Service sont des décisions ultérieures. Un runner GitHub éphémère ne constitue pas un stockage persistant.

## 10. Hypothèses ouvertes
Volume exact, schéma et disponibilité des fichiers, clés des observations, correspondance PTCAR, définition des circulations, compatibilité des périmètres statistiques, version et conditions de publication Power BI. Ne pas les considérer comme validées avant vérification.
