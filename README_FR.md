<div align="center">

[![English](https://img.shields.io/badge/EN-English-2563eb?style=flat-square)](README.md) · [![Français](https://img.shields.io/badge/FR-Fran%C3%A7ais-6b7280?style=flat-square)](README_FR.md)

# OpenGateLLM × NeoMundi

**Un connecteur externe et non intrusif qui transforme la table `usage`
d'OpenGateLLM en mesures comportementales signées et vérifiables
indépendamment — aucune modification du cœur d'OpenGateLLM.**

**[Ce que c'est](#ce-que-c-est)** · **[Ce que ce n'est pas](#ce-que-ce-n-est-pas)** · **[Décision d'architecture](docs/ARCHITECTURE_DECISION.md)** · **[Limites](LIMITATIONS.md)** · **[État](#état-honnête)**

</div>

---

🔴 **Dépôt privé de préparation de pilote.** Ce connecteur cible
[OpenGateLLM](https://github.com/etalab-ia/OpenGateLLM), le moteur open
source derrière Albert API de la DINUM, en préparation d'une proposition
de pilote. **Aucune affirmation ici ne porte sur l'instance institutionnelle
Albert API** — tout est construit et qualifié contre une instance
OpenGateLLM auto-hébergée de test, avec des données synthétiques. La DINUM
n'est pas présentée comme partenaire à ce stade ; ce dépôt n'en est pas la
preuve.

## Ce que c'est

Un connecteur qui observe les interactions LLM **après** leur exécution
par OpenGateLLM, en lisant la table Postgres durable `usage` d'OpenGateLLM
(une ligne par requête terminée : `request_id`, `router_name`,
`provider_model_name`, `latency`, `ttft`, comptages de jetons, `cost`,
`kwh`, `kgco2eq`) via un rôle de base de données en lecture seule, et en
soumettant chaque nouvelle ligne comme une mesure NeoMundi signée. Il pilote
le contrat de mesure `neomundi` (l'interface JSON RGC déjà partagée par les
produits NeoMundi) et n'en réimplémente rien. Voir
[docs/ARCHITECTURE_DECISION.md](docs/ARCHITECTURE_DECISION.md) pour les
raisons de ce choix face aux alternatives d'OpenGateLLM (`/metrics`
Prometheus, agrégé uniquement ; `GET /v1/usage`, REST, agrégé par jour).

## Ce que ce n'est pas

- **Pas une modification d'OpenGateLLM.** Aucun fichier d'OpenGateLLM n'est
  modifié. Le connecteur est un client externe, en lecture seule, d'une
  seule table.
- **Pas un évaluateur.** Il transporte des mesures, il ne les interprète pas.
- **Pas un traceur.** Il n'existe aucune voie « trace seule » : clore une
  mesure est une observation facturée.
- **Pas un vérificateur de vérité.** NeoMundi vérifie l'intégrité et
  l'authenticité, pas si une réponse était correcte — et OpenGateLLM ne
  stocke jamais le texte des prompts ou des réponses nulle part dans sa
  propre pile, donc toute affirmation au niveau du contenu est hors de
  portée de ce connecteur par construction, pas par omission.
- **Pas la preuve d'un pilote Albert API.** La DINUM n'est pas présentée
  comme partenaire ; l'instance institutionnelle Albert API n'est jamais
  ciblée.

## Installation

Non publié. Travail précoce, privé, pré-exécution (niveau de preuve
**E0** — voir [État honnête](#état-honnête)).

## Démarrage rapide

```python
from opengatellm_neomundi import UsageTablePoller, MeasurementSink

poller = UsageTablePoller(
    dsn="postgresql://ro_user:***@host:5432/opengatellm",
    sink=MeasurementSink(base_url="https://api.neomundi.io", api_key=...),
)
poller.run_once()
```

🔴 **Pas encore exécutable contre une instance réelle.** Aucune instance de
test OpenGateLLM auto-hébergée n'a encore été déployée.

## État honnête

| | |
|---|---|
| Suite de tests hors ligne | 12 tests, verts sur les 6 déclinaisons de la matrice CI (Linux/macOS/Windows × Python 3.12/3.13) — [run 51533576341](https://github.com/neomundi-io/neomundi-opengatellm-connector/actions/runs/51533576341), 2026-12-24 |
| Exécution réelle | 0 observation — aucune instance de test déployée |
| Instance OpenGateLLM auto-hébergée | Pas encore déployée (OVHcloud Public Cloud, en attente d'un identifiant de provisionnement scopé) |
| Maturité | experimental |

Lire [LIMITATIONS.md](LIMITATIONS.md) avant de tirer une conclusion de quoi
que ce soit dans ce dépôt.

## Licence

Apache-2.0. Voir [LICENSE](LICENSE).
