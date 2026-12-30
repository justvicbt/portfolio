-- Un même numéro de banque existe avec et sans zéros de tête : on garde l'écriture sans zéros.
CREATE TEMP MACRO sans_zeros(numero) AS coalesce(nullif(ltrim(numero, '0'), ''), '0');

CREATE TEMP TABLE brut AS
SELECT row_number() OVER () AS id, *
FROM read_csv(
    getvariable('fichier'),
    header = true,
    timestampformat = '%Y/%m/%d %H:%M',
    columns = {
        'horodatage':   'TIMESTAMP',
        'banque_de':    'VARCHAR',
        'compte_de':    'VARCHAR',
        'banque_vers':  'VARCHAR',
        'compte_vers':  'VARCHAR',
        'montant_recu': 'DOUBLE',
        'devise_recue': 'VARCHAR',
        'montant_paye': 'DOUBLE',
        'devise_payee': 'VARCHAR',
        'mode':         'VARCHAR',
        'etiquette':    'TINYINT'
    }
);

-- Une ligne par compte et par écriture rencontrée de sa banque.
CREATE TABLE ecritures AS
SELECT sans_zeros(banque_de) AS banque, compte_de AS compte, banque_de AS ecriture FROM brut
UNION
SELECT sans_zeros(banque_vers), compte_vers, banque_vers FROM brut;

-- Sans l'étiquette de blanchiment : elle part dans une table à part,
-- que les scénarios n'ont pas le droit de lire.
CREATE TABLE transactions AS
SELECT * EXCLUDE (etiquette)
         REPLACE (sans_zeros(banque_de) AS banque_de, sans_zeros(banque_vers) AS banque_vers)
FROM brut
ORDER BY id;

CREATE TABLE lignes_tentatives AS
SELECT ligne, tentative, texte,
       strptime(c[1], '%Y/%m/%d %H:%M') AS horodatage,
       sans_zeros(c[2]) AS banque_de, c[3] AS compte_de,
       sans_zeros(c[4]) AS banque_vers, c[5] AS compte_vers,
       c[6]::DOUBLE AS montant_recu, c[7] AS devise_recue,
       c[8]::DOUBLE AS montant_paye, c[9] AS devise_payee,
       c[10] AS mode, c[11]::TINYINT AS etiquette
FROM (SELECT *, str_split(texte, ',') AS c FROM patterns);

-- Une ligne par transaction de blanchiment ; ligne et tentative sont vides si Patterns ne la cite pas.
-- Le rang apparie une à une les lignes strictement identiques, identiques dit combien il y en a.
CREATE TABLE blanchiment AS
WITH etiquetees AS (
    SELECT id, etiquette, t.* EXCLUDE (id), row_number() OVER (champs ORDER BY id) AS rang,
           count(*) OVER champs AS identiques
    FROM transactions t JOIN (SELECT id, etiquette FROM brut WHERE etiquette = 1) USING (id)
    WINDOW champs AS (PARTITION BY horodatage, banque_de, compte_de, banque_vers, compte_vers,
                      montant_recu, devise_recue, montant_paye, devise_payee, mode, etiquette)
),
listees AS (
    SELECT *, row_number() OVER (champs ORDER BY ligne) AS rang
    FROM lignes_tentatives
    WINDOW champs AS (PARTITION BY horodatage, banque_de, compte_de, banque_vers, compte_vers,
                      montant_recu, devise_recue, montant_paye, devise_payee, mode, etiquette)
)
SELECT id, ligne, tentative, identiques
FROM etiquetees
LEFT JOIN listees USING (horodatage, banque_de, compte_de, banque_vers, compte_vers,
                         montant_recu, devise_recue, montant_paye, devise_payee, mode, etiquette, rang)
ORDER BY id;
