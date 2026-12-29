-- Description des tentatives. Lit les étiquettes : aucun scénario ne doit s'en servir.
CREATE TEMP TABLE mouvements AS
SELECT id, tentative, schema, horodatage,
       banque_de || '-' || compte_de AS de, banque_vers || '-' || compte_vers AS vers,
       montant_paye * taux.dollars AS dollars
FROM blanchiment
JOIN transactions USING (id)
JOIN tentatives USING (tentative)
LEFT JOIN taux ON devise = devise_payee;

-- Tentatives entières, fin de simulation comprise.
CREATE TEMP TABLE mesures AS
WITH comptes AS (
    SELECT tentative, count(DISTINCT compte) AS comptes
    FROM (SELECT tentative, unnest([de, vers]) AS compte FROM mouvements)
    GROUP BY tentative
),
fenetres AS (
    SELECT tentative, count(*) OVER (PARTITION BY tentative ORDER BY horodatage
        RANGE BETWEEN INTERVAL 96 HOUR PRECEDING AND CURRENT ROW) AS n
    FROM mouvements
),
meilleures AS (SELECT tentative, max(n) AS meilleure FROM fenetres GROUP BY tentative)
SELECT tentative, schema,
       count(*) AS transactions,
       any_value(comptes) AS comptes,
       epoch(max(horodatage) - min(horodatage)) / 86400 AS jours,
       sum(dollars) AS dollars,
       datediff('day', min(horodatage), max(horodatage)) + 1 AS jours_calendrier,
       any_value(meilleure) / count(*) AS part_fenetre,
       count(*) FILTER (horodatage >= getvariable('fin_periode')::TIMESTAMP) AS apres
FROM mouvements JOIN comptes USING (tentative) JOIN meilleures USING (tentative)
GROUP BY tentative, schema;

-- Comptes actifs pendant la période utile. Ordinaire : aucune transaction de blanchiment, même après.
CREATE TEMP TABLE population AS
WITH actifs AS (
    SELECT banque_de AS banque, compte_de AS compte FROM transactions
    WHERE horodatage < getvariable('fin_periode')::TIMESTAMP
    UNION
    SELECT banque_vers, compte_vers FROM transactions
    WHERE horodatage < getvariable('fin_periode')::TIMESTAMP
),
blanchisseurs AS (
    SELECT banque_de AS banque, compte_de AS compte FROM transactions JOIN blanchiment USING (id)
    UNION
    SELECT banque_vers, compte_vers FROM transactions JOIN blanchiment USING (id)
)
SELECT actifs.*, blanchisseurs.compte IS NULL AS ordinaire
FROM actifs LEFT JOIN blanchisseurs USING (banque, compte);
