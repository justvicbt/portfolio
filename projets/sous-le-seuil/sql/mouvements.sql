-- Transactions des tentatives. Lit les étiquettes : aucun scénario ne doit s'en servir.
CREATE OR REPLACE TEMP TABLE mouvements AS
SELECT id, tentative, schema, horodatage,
       banque_de || '-' || compte_de AS de, banque_vers || '-' || compte_vers AS vers,
       montant_paye * taux.dollars AS dollars
FROM blanchiment
JOIN transactions USING (id)
JOIN tentatives USING (tentative)
LEFT JOIN taux ON devise = devise_payee;
