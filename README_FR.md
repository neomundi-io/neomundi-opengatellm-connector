# OpenGateLLM × NeoMundi

[English](README.md) · [Cas d’usage](docs/USE_CASE_DRAFT.md) · [Résultats détaillés](docs/EXPERIMENTATION_MATRIX.md) · [Limites](LIMITATIONS.md)

**OpenGateLLM achemine les requêtes vers les modèles. NeoMundi aide à documenter ce qui s’est passé et à repérer les réponses à revoir.** Nous avons testé la passerelle open source sur une instance auto-hébergée, avec des questions synthétiques. Le service institutionnel Albert API est hors du périmètre de ces essais, qui ont été menés par NeoMundi.

## Deux façons de mesurer

| Mode | Ce qu’on obtient |
| --- | --- |
| **Connecteur en lecture seule** | Il relit les métadonnées des requêtes réussies dans la table PostgreSQL `usage` après leur exécution. Le routage, les jetons et la latence peuvent être associés à une observation NeoMundi. La qualification E2 a soumis cinq observations réelles et retrouvé les cinq dans l’API de mesure. |
| **Banc d’essai sur les réponses** | Un script séparé collecte les questions et réponses synthétiques. NeoMundi compare les réponses et signale les affirmations à vérifier. Quand un document de référence est fourni, l’évaluation peut citer le passage de la réponse qui manque d’appui. |

[Preuve de qualification E2](evidence/e2_qualification_20261224T140600Z.json) · [Architecture](docs/ARCHITECTURE_DECISION.md)

## Quatre cas d’usage testés

| Question | Ce que l’essai a mis en évidence |
| --- | --- |
| **RSA · Quelles pièces fournir ?** | Sur huit réponses à la même question, six ont été signalées. La lecture des réponses a confirmé que trois d’entre elles donnaient des numéros Cerfa différents pour un même formulaire. [Données](experiments/20261224_stability/) |
| **France Travail · Quels droits et quels montants ?** | Trente réponses sur cinq situations synthétiques. Pour le cumul emploi-chômage, six réponses à la même question ont donné des indications incompatibles, dont une annonçant la suppression de l’allocation. [Données](experiments/20261224_france_travail/) |
| **Impôts · Une affirmation est-elle étayée par la source ?** | Trente réponses ont été signalées. Sur un cas de prélèvement à la source, l’évaluateur documentaire a isolé une date et une référence de décret que le document fourni n’étayait pas. [Données](experiments/20261225_impots/) |
| **Santé · Un remboursement est-il expliqué de façon cohérente ?** | Trente réponses ont été signalées. Une même réponse sur les indemnités journalières donnait trois plafonds contradictoires. Certains résultats d’ancrage étaient partiels. [Données](experiments/20261225_sante/) |

## Ce que NeoMundi améliore

Sur une réponse France Travail déjà identifiée comme problématique, l’évaluation générique a produit un score de factualité. Avec le texte de référence, l’évaluateur documentaire a isolé **dix affirmations non étayées**, avec des extraits à vérifier. Un relecteur peut ainsi retrouver ce qu’il doit contrôler. L’essai mesure ce gain de diagnostic. Il n’évalue pas une correction des réponses du modèle. [Comparaison avec et sans référence](docs/EXPERIMENTATION_MATRIX.md#7-activating-cohere-document-grounding--sharper-cited-detection)

Un signal mérite une relecture. Ces essais bornés documentent un modèle et une instance de test. Les textes de réponse passent par le banc d’essai séparé : le connecteur `usage` lit uniquement les métadonnées disponibles. [Limites et portée](LIMITATIONS.md)

## Essayer le connecteur

Python 3.12 ou 3.13. La version expérimentale s’installe depuis le dépôt.

```bash
python -m pip install git+https://github.com/neomundi-io/neomundi-opengatellm-connector.git
```

[Exemple hors ligne](examples/01_dry_run.py) · [Notebook de démarrage](notebooks/quickstart.ipynb) · [Catalogue des connecteurs](https://github.com/neomundi-io/neomundi-integrations/blob/main/CATALOG_FR.md#opengatellm)

Pour les appels réels, configurez un rôle PostgreSQL en lecture seule, un curseur persistant et vos identifiants NeoMundi. Chaque observation soumise est une mesure facturable. [Configuration et qualification](docs/QUALIFICATION_PLAN.md)

Licence [Apache-2.0](LICENSE).
