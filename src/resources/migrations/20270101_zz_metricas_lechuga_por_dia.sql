-- Metricas de lechuga dejando un dia fuera; aplicar despues de 20270101_modelos_lechuga_cultivo1.sql.
BEGIN;

UPDATE modelos_ml
SET descripcion = 'Modelo predictivo RandomForest para cultivo de Lechugas. Métricas dejando un día fuera cada vez; solo 5 días de datos. Sin validar en campo: puede recomendar regar suelo húmedo y no regar suelo seco.',
    precision_modelo = 90.34, precision_score = 0.6047, recall_score = 0.8667, f1_score = 0.7123
WHERE id = 2 AND ruta_archivo = 'modelo_riego_lettuce_rf.joblib';

UPDATE modelos_ml
SET descripcion = 'Modelo predictivo XGBoost para cultivo de Lechugas. Métricas dejando un día fuera cada vez; solo 5 días de datos. Sin validar en campo: puede recomendar regar suelo húmedo y no regar suelo seco.',
    precision_modelo = 90.34, precision_score = 0.6047, recall_score = 0.8667, f1_score = 0.7123
WHERE id = 7 AND ruta_archivo = 'modelo_riego_lettuce_xgb.joblib';

COMMIT;
