-- Les quatre scénarios. Ne lit que transactions et taux : ni étiquette, ni Patterns, ni mode de paiement.

-- Une fenêtre : 4 jours de chauffe, puis 6 de mesure. Transferts vers soi-même écartés, montants en dollars.
CREATE OR REPLACE TEMP TABLE flux AS
SELECT id, horodatage,
       banque_de || '-' || compte_de AS de, banque_vers || '-' || compte_vers AS vers,
       montant_paye * paye.dollars AS envoye, montant_recu * recu.dollars AS recu
FROM transactions
JOIN taux paye ON paye.devise = devise_payee
JOIN taux recu ON recu.devise = devise_recue
WHERE horodatage >= getvariable('debut_chauffe')::TIMESTAMP AND horodatage < getvariable('fin_mesure')::TIMESTAMP
  AND (banque_de, compte_de) <> (banque_vers, compte_vers);

-- Très forte activité pendant la chauffe : 100 contreparties différentes ou plus.
CREATE OR REPLACE TEMP TABLE exclus AS
SELECT compte
FROM (SELECT de AS compte, vers AS autre, horodatage FROM flux
      UNION ALL SELECT vers, de, horodatage FROM flux)
WHERE horodatage < getvariable('debut_mesure')::TIMESTAMP
GROUP BY compte HAVING count(DISTINCT autre) >= 100;

-- Contreparties différentes dans les 96 heures qui précèdent chaque paiement.
CREATE OR REPLACE TEMP TABLE compteurs AS
SELECT scenario, compte, id, horodatage,
       count(DISTINCT autre) OVER (PARTITION BY scenario, compte ORDER BY horodatage
           RANGE BETWEEN INTERVAL 96 HOUR PRECEDING AND CURRENT ROW) AS n
FROM (SELECT 'Dispersion' AS scenario, de AS compte, vers AS autre, id, horodatage FROM flux
      UNION ALL SELECT 'Collecte', vers, de, id, horodatage FROM flux)
WHERE compte NOT IN (SELECT compte FROM exclus);

-- Une somme reçue, puis une somme envoyée égale à 5 % près dans les 96 heures.
CREATE OR REPLACE TEMP TABLE passages AS
SELECT entree.vers AS compte, entree.id AS id_entree, sortie.id AS id_sortie,
       sortie.horodatage, entree.recu AS somme
FROM flux entree
JOIN flux sortie ON sortie.de = entree.vers
    AND sortie.horodatage BETWEEN entree.horodatage AND entree.horodatage + INTERVAL 96 HOUR
    AND sortie.envoye BETWEEN 0.95 * entree.recu AND 1.05 * entree.recu
WHERE entree.vers NOT IN (SELECT compte FROM exclus);

-- Valeur à comparer au seuil, à la date où elle est connue.
CREATE OR REPLACE TEMP VIEW alertes AS
SELECT * FROM (
    SELECT 'Montant élevé' AS scenario, de AS compte, horodatage, envoye AS valeur FROM flux
    UNION ALL SELECT scenario, compte, horodatage, n FROM compteurs
    UNION ALL SELECT 'Compte de passage', compte, horodatage, somme FROM passages)
WHERE horodatage >= getvariable('debut_mesure')::TIMESTAMP;

-- Valeur la plus forte parmi les alertes auxquelles chaque transaction a contribué.
CREATE OR REPLACE TEMP TABLE participations AS
SELECT 'Montant élevé' AS scenario, id, de AS compte, envoye AS valeur
FROM flux WHERE horodatage >= getvariable('debut_mesure')::TIMESTAMP
UNION ALL
SELECT * FROM (
    SELECT scenario, id, compte,
           max(CASE WHEN horodatage >= getvariable('debut_mesure')::TIMESTAMP THEN n END) OVER (
               PARTITION BY scenario, compte ORDER BY horodatage
               RANGE BETWEEN CURRENT ROW AND INTERVAL 96 HOUR FOLLOWING) AS valeur
    FROM compteurs)
WHERE valeur IS NOT NULL
UNION ALL
SELECT 'Compte de passage', id, compte, max(somme)
FROM (SELECT unnest([id_entree, id_sortie]) AS id, compte, somme FROM passages
      WHERE horodatage >= getvariable('debut_mesure')::TIMESTAMP)
GROUP BY id, compte;
