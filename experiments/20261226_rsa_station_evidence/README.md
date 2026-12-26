# OpenGateLLM — lot RSA vérifiable dans Station

Le 26 décembre 2026, Station a enregistré 16 observations sur des données fictives. Huit réponses ont été générées par Olala via une instance de test auto-hébergée d’OpenGateLLM. Les huit témoins sont des réponses rédigées et vérifiées à partir de [Service Public](https://www.service-public.gouv.fr/particuliers/vosdroits/F19778) et de [la Caf](https://caf.fr/allocataires/vies-de-famille/articles/la-declaration-trimestrielle-de-ressources-mode-d-emploi). Le service Albert API n’a pas été testé.

- **Répétitions OpenGateLLM** : quatre alertes sur sept mesures complètes. Une huitième mesure est partielle et a été signalée pour ce motif.
- **Témoins** : une fausse alerte sur huit réponses correctes. Les huit mesures sont complètes. Cette proportion décrit le lot, avec des questions témoins plus ciblées que la question ouverte.
- **Preuve** : 16 observations rattachées à 16 contrats RGC signés, dossier assemblé avec NeoMundi Evidence, et attestation de composition signée par une clé d’essai dédiée. La clé publique RGC est publiée par l’API de mesure.
- **Vérification** : 15 contrôles réussis, deux hors du périmètre de la vérification technique. La copie de test contient une valeur de contrat changée, avec des sommes ZIP recalculées. Le vérificateur a rejeté le contrat modifié et la composition altérée.

[Registre des observations Station](station-ids.json) · [Décisions](decisions.json) · [Sources des témoins](references.json) · [Dossier Evidence](evidence-rsa-station.zip) · [Rapport de vérification](verification.txt) · [Contre-épreuve](verification-copie-alteree.txt)

## Vérifier hors ligne

Préparer `neomundi-evidence-verify[attestations]==0.4.2`, récupérer le [trousseau public RGC](https://api.neomundi.io/v1/rgc/jwks) et télécharger séparément le [magasin public de la clé d’assemblage d’essai](trust-store-essai.json). Le trousseau joint à ce dossier est une copie de référence. Une fois les deux clés disponibles, la commande fonctionne hors ligne.

```bash
neomundi-evidence verify evidence-rsa-station.zip \
  --jwks issuer-jwks.json --attestation evidence-rsa-station.zip.jws \
  --trust-store trust-store-essai.json --allow-test-keys --strict
```

Le statut de clé d’essai autorise la vérification de la composition de ce dossier expérimental. La vérification ne porte ni sur la justesse générale du modèle, ni sur un horodatage indépendant. [Campagne dans Station](https://station.neomundi.org/)
