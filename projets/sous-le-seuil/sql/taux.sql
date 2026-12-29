-- Un dollar par unité de devise, déduit des seuls virements entre cette devise et le dollar
-- des jours 1 à 4, puis figé. Rapport des sommes : les petits montants arrondis pèsent peu.
-- Somme décimale exacte : en virgule flottante, le taux changerait au dernier chiffre à chaque calcul.
CREATE OR REPLACE TEMP TABLE taux AS
SELECT 'US Dollar' AS devise, 1.0::DOUBLE AS dollars, NULL::BIGINT AS virements
UNION ALL
SELECT devise, sum(en_dollars::DECIMAL(38, 6))::DOUBLE / sum(en_devise::DECIMAL(38, 6))::DOUBLE, count(*)
FROM (
    SELECT devise_payee AS devise, montant_paye AS en_devise, montant_recu AS en_dollars, horodatage
    FROM transactions WHERE devise_recue = 'US Dollar' AND devise_payee <> 'US Dollar'
    UNION ALL
    SELECT devise_recue, montant_recu, montant_paye, horodatage
    FROM transactions WHERE devise_payee = 'US Dollar' AND devise_recue <> 'US Dollar'
)
WHERE horodatage < TIMESTAMP '2022-09-05'
GROUP BY devise;
