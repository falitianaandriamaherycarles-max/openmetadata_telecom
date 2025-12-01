# Analyse de la rentabilité par type de facturation et par ville

#Opération OLAP : Slice and Dice (Découpage/Tranchage) et Roll-up (Agrégation).

SELECT
    da.Ville,
    doffre.Type_facturation,
    SUM(fc.Montant_facture_eur) AS Revenu_Total_EUR
FROM
    FAITS_CDR fc
JOIN
    DIM_ABONNE da ON fc.FK_ID_abonne = da.ID_abonne
JOIN
    DIM_OFFRE doffre ON fc.FK_ID_offre = doffre.ID_offre
GROUP BY
    da.Ville,
    doffre.Type_facturation
ORDER BY
    da.Ville,
    Revenu_Total_EUR DESC;

# Tendance de consommation de données par mois et par marque de téléphone

# Opération OLAP : Drill-across (Analyse croisée de plusieurs dimensions) et Roll-up temporel.

SELECT
    dt.Annee,
    dt.Mois,
    dap.Marque,
    SUM(fc.Volume_octets) AS Volume_Total_Data_Octets
FROM
    FAITS_CDR fc
JOIN
    DIM_TEMPS dt ON fc.FK_ID_temps = dt.ID_temps
JOIN
    DIM_APPAREIL dap ON fc.FK_ID_appareil = dap.ID_appareil
GROUP BY
    dt.Annee,
    dt.Mois,
    dap.Marque
ORDER BY
    dt.Annee, dt.Mois, dap.Marque;

# Analyse des utilisateurs "gourmands" par offre commerciale

# Opération OLAP : Drill-through (pour descendre au niveau de l'abonné) et Filtering (filtrage sur Type_communication).

SELECT
    doffre.Nom_offre_commerciale,
    AVG(fc.Duree_sec) AS Duree_Moyenne_Appel_Secondes
    -- Note: Un COUNT(DISTINCT da.ID_abonne) permettrait de compter le nombre unique d'abonnés par offre
FROM
    FAITS_CDR fc
JOIN
    DIM_OFFRE doffre ON fc.FK_ID_offre = doffre.ID_offre
JOIN
    DIM_SERVICE ds ON fc.FK_ID_service = ds.ID_service
WHERE
    ds.Type_communication = 'Voix'
GROUP BY
    doffre.Nom_offre_commerciale;


# Analyse de l'utilisation des technologies réseau

# Opération OLAP : Drill-across ciblé sur une dimension technique.

SELECT
    dap.Type_technologie,
    AVG(fc.Volume_octets) AS Volume_Moyen_Par_Session_Octets,
    COUNT(fc.ID_CDR) AS Nombre_Sessions
FROM
    FAITS_CDR fc
JOIN
    DIM_APPAREIL dap ON fc.FK_ID_appareil = dap.ID_appareil
WHERE
    fc.Volume_octets > 0 -- On ne regarde que les sessions de data
GROUP BY
    dap.Type_technologie;
