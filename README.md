# Apple Health Transfer · v4.0.1

Convert Apple Health exports locally into workout FIT and TCX files, Fitbit-style daily CSVs, experimental wellness files, and a searchable health archive.

[English](#en) · [中文](#zh) · [Français](#fr) · [Italiano](#it) · [Español](#es) · [Deutsch](#de) · [日本語](#ja) · [Русский](#ru)

**Author and maintainer:** [Chaoran Chen (@Andyccr)](AUTHORS.md)

<a id="en"></a>
## English

### 1. Installation and export
Install Python 3.10+ (include Tkinter for graphical selection). No pip dependencies. On iPhone, open Health → profile → Export All Health Data. Transfer the ZIP to your computer. Extract this tool into a separate directory. Keep the original ZIP private.

### 2. Run the converter

Extract `apple-health-transfer-v4.0.1.zip` and open the folder containing `convert.py`. On Windows, double-click `run.bat` and select the Apple ZIP. Cancel the file picker to select an extracted export folder. For terminal use, open PowerShell or Terminal in the tool folder and run the matching command below. Replace the input and output paths with your own, keeping the quotes for paths with spaces.

```powershell
python convert.py "C:\Health Data\export.zip" "C:\Health Data\garmin-v4"
```

```sh
python3 convert.py "$HOME/Health Data/export.zip" "$HOME/Health Data/garmin-v4"
```

Use a new output directory outside the input folder. Omit the output argument to create a timestamped sibling of the input. The program prints the destination. It extracts ZIPs temporarily and makes a separate archive copy, so allow room for both and for the generated files.

### 3. Import workouts and daily steps

1. **Workouts.** Sign in to [Garmin Connect Import](https://connect.garmin.com/modern/import) in a browser. Select a single file from `fit/`, submit it, and open the resulting activity. Compare its start time, distance, route and heart-rate chart with Apple Fitness. If the upload fails, try the same filename stem from `tcx/`. Once a file succeeds, skip other copies of that workout, including any GPX already imported.
2. **Daily steps.** Open `fitbit_import/TEST_Activities.csv` in a text editor, note its date and step count, then upload it on the same page. If prompted, choose English, metric length (cm/m/km), kilograms, ISO date (`2026-12-31`) and number format `1,234.56`. Check daily steps for that exact date. The test file contains a day from your export and is generated only when a day has positive steps.
3. **Remaining daily history.** If the sample works, upload `Activities_YYYY.csv` one year at a time. Optionally upload `Body_YYYY.csv` for weight and available BMI/body-fat values. Garmin gives its own data precedence and overlapping dates can cause rejection. Garmin documents imports of Fitbit exports. This tool generates a matching layout, so acceptance depends on Garmin's server. If rejected, retain the CSVs for local use.

### 4. Outputs and limitations
`fit/`: activity files; `tcx/`: alternatives. `fitbit_import/`: daily steps, distance, calories, floors and body data. `wellness/`: experimental monitoring FIT and separate CSVs (heart rate, sleep, HRV, oxygen, etc.); do not bulk upload. `health_csv/`: every database record type, original values and units, manifest. `archive/`: original export directory and SQLite. `report.json` and module reports: conversion details and skipped records. No cloud upload by the tool. Steps and other interval totals use approximate minute allocation and maximum across source names, not Apple's priority algorithm. Missing Fitbit activity fields use zero placeholders, not measurements; body fat conversion assumes HealthKit fractional values. Sleep, HRV, all-day heart rate and oxygen are not verified Garmin imports. Workout matching and GPS distances may differ from Apple; unsupported sports become generic. The earlier v3 test imported 52 steps successfully; this does not certify every metric or v4 server compatibility. Keep backups. If no XML is found, select the original export containing a HealthData root; if multiple exports exist, select just one. Inspect reports on errors. Run `python -m unittest test_transfer` for local tests.

### 5. Rerun a single export and troubleshoot

Run the commands below from the tool folder after a successful conversion. These use the existing SQLite archive. Choose fresh output folders to keep each run comparable. On Windows, use `python` or open `fitbit_only.bat` / `wellness_only.bat` and select `archive/health.sqlite`. The two batch files write to the default sibling output folders and can overwrite matching filenames.

```sh
python3 fitbit.py "garmin-v4/archive/health.sqlite" "fitbit-rerun"
python3 wellness.py "garmin-v4/archive/health.sqlite" "wellness-rerun"
python3 health_csv.py "garmin-v4/archive/health.sqlite" "health-csv-rerun"
```

If Python is missing, check `python --version` on Windows or `python3 --version` on macOS/Linux. If a picker fails, use the commands with explicit paths. When a workout has no map or heart rate, check `gps_points` and `heart_rate_points` in the top-level `report.json`. Apple can export indoor workouts without GPS. Keep the route subfolder with the XML when using extracted input.

<a id="zh"></a>
## 中文

### 1. 安装与导出
安装 Python 3.10 以上（图形选择窗口需要 Tkinter），无需 pip 安装依赖。在 iPhone 健康 App 中打开个人头像 → 导出所有健康数据，将 ZIP 传到电脑。将本工具解压至独立目录，原始健康文件不要公开。

### 2. 运行转换工具

解压 `apple-health-transfer-v4.0.1.zip`，进入含 `convert.py` 的文件夹。Windows 可双击 `run.bat` 并选苹果健康导出的 ZIP。取消文件选择可改选已解压的导出文件夹。也可以在工具目录打开 PowerShell 或终端，按系统运行下面的命令。把示例路径换成实际路径，路径含空格时保留引号。

```powershell
python convert.py "C:\Health Data\export.zip" "C:\Health Data\garmin-v4"
```

```sh
python3 convert.py "$HOME/Health Data/export.zip" "$HOME/Health Data/garmin-v4"
```

输出目录需尚未创建，并位于输入文件夹外。省略输出参数会在输入旁创建带时间戳的目录。终端会打印输出位置。ZIP 会临时解压，工具还会另存一份原始导出，请预留磁盘空间。

### 3. 将运动和日常步数导入佳明

1. **运动记录。** 用电脑浏览器登录 [Garmin Connect 导入页面](https://connect.garmin.com/modern/import)。先上传 `fit/` 中的一项运动，然后打开已导入的活动，与苹果健身核对开始时间、距离、路线和心率曲线。FIT 上传失败时，试试 `tcx/` 中同名的备用文件。每项运动只导入一次，之前已上传的 GPX 也算在内。
2. **日常步数。** 用记事本打开 `fitbit_import/TEST_Activities.csv`，记下日期和步数，再从同一个导入页面上传。如果出现选项，选择 English、厘米/米/公里、千克、日期格式 `2026-12-31`、数字格式 `1,234.56`。去 Garmin 的日常步数页面核对这一天。测试文件取自你真实导出中的一个有步数日期，有正步数时才会生成。
3. **其余历史数据。** 样例成功后逐年上传 `Activities_YYYY.csv`，也可上传 `Body_YYYY.csv` 导入体重和可用的 BMI、体脂。佳明原有记录优先，日期重叠时可能拒绝导入。佳明的说明面向 Fitbit 原生导出，本工具生成同类格式的 CSV，实际能否接收由 Garmin 服务器决定。上传遭拒时仍可在本地使用 CSV。

### 4. 输出与限制
`fit/` 为运动，`tcx/` 为备用；`fitbit_import/` 为日常步数、距离、热量、楼层和身体指标；`wellness/` 为实验性监测 FIT 和心率、睡眠、HRV、血氧等 CSV，不要批量上传；`health_csv/` 按数据库记录类型保存原始数值、单位和清单；`archive/` 保存原始目录和 SQLite；各 `report.json` 记录转换和跳过情况。工具不联网。分钟分配和跨来源取最大值仅为近似去重，不是苹果官方算法。缺失活动指标以零占位，体脂换算假设原值为比例。全天心率、睡眠、HRV、血氧尚未验证可导入。运动匹配和 GPS 距离可能有差异，未知运动使用通用类型。此前 v3 的 52 步测试成功不代表所有指标或 v4 已通过服务器验证。保留备份。找不到 XML 时选择含 HealthData 根节点的原始导出；多个导出需单独选择。报错查看报告。运行 `python -m unittest test_transfer` 可进行本地测试。

### 5. 单独重导出与排错

首次转换完成后，可在工具目录运行下面的命令，复用 SQLite 存档。请给每次重导出指定新目录。Windows 把 `python3` 换成 `python`，也可以双击 `fitbit_only.bat` 或 `wellness_only.bat` 并选择 `archive/health.sqlite`。批处理写入默认目录，可能覆盖同名结果。

```sh
python3 fitbit.py "garmin-v4/archive/health.sqlite" "fitbit-rerun"
python3 wellness.py "garmin-v4/archive/health.sqlite" "wellness-rerun"
python3 health_csv.py "garmin-v4/archive/health.sqlite" "health-csv-rerun"
```

如果系统找不到 Python，先运行 `python --version` 或 `python3 --version`。文件选择窗口无法打开时，直接传入路径。运动地图或心率缺失时，查看主目录 `report.json` 中的 `gps_points` 与 `heart_rate_points`。室内运动可能没有 GPS。使用已解压的苹果导出时，把路线子目录与 XML 一起保留。

<a id="fr"></a>
## Français

### 1. Installation et exportation
Installez Python 3.10 ou supérieur, avec Tkinter pour les dialogues graphiques. Aucune dépendance pip. Sur iPhone, ouvrez Santé → profil → Exporter toutes les données de santé. Transférez le ZIP sur votre ordinateur et décompressez cet outil séparément. Gardez les données privées.

### 2. Lancer la conversion

Décompressez `apple-health-transfer-v4.0.1.zip` et ouvrez le dossier contenant `convert.py`. Sous Windows, double-cliquez sur `run.bat` et choisissez le ZIP Apple. Annulez la sélection du fichier pour choisir un dossier déjà extrait. Pour utiliser la ligne de commande, ouvrez PowerShell ou le terminal dans le dossier de l’outil et adaptez les chemins ci-dessous. Gardez les guillemets si un chemin contient des espaces.

```powershell
python convert.py "C:\Health Data\export.zip" "C:\Health Data\garmin-v4"
```

```sh
python3 convert.py "$HOME/Health Data/export.zip" "$HOME/Health Data/garmin-v4"
```

Choisissez un nouveau dossier de sortie hors du dossier source. Sans cet argument, un dossier voisin horodaté est créé. Le programme indique sa destination. Prévoyez de la place pour l’extraction temporaire, la copie de l’export et les fichiers produits.

### 3. Importer les entraînements et les pas

1. **Entraînements.** Connectez-vous à [Garmin Connect](https://connect.garmin.com/modern/import) dans un navigateur. Importez un fichier de `fit/`, puis vérifiez l’heure de départ, la distance, le parcours et le graphique de fréquence cardiaque. Si le FIT échoue, utilisez le fichier du même nom dans `tcx/`. Gardez une seule copie par séance, y compris si un GPX a déjà été importé.
2. **Pas quotidiens.** Ouvrez `fitbit_import/TEST_Activities.csv` dans un éditeur et relevez la date et les pas. Chargez-le sur cette même page. Si demandé, sélectionnez English, cm/m/km, kg, date `2026-12-31` et format numérique `1,234.56`. Vérifiez les pas à la date exacte. Le fichier est créé si l’export contient une journée avec des pas.
3. **Historique.** Si l’essai fonctionne, chargez `Activities_YYYY.csv` année par année, puis éventuellement `Body_YYYY.csv` pour le poids, l’IMC et la masse grasse disponibles. Garmin donne la priorité à ses propres données et peut rejeter les dates en double. Garmin documente les exports provenant de Fitbit. Les CSV produits ici suivent leur structure et restent utilisables localement en cas de refus.

### 4. Résultats et limites
`fit/` et `tcx/` : activités ; `fitbit_import/` : pas, distance, calories, étages et mesures corporelles ; `wellness/` : FIT expérimental et CSV de fréquence cardiaque, sommeil, VFC, oxygène, etc., sans importation massive ; `health_csv/` : valeurs et unités originales par type avec manifeste ; `archive/` : export original et SQLite. Consultez les rapports JSON pour les erreurs. Aucun envoi réseau. La répartition par minute et le maximum entre sources sont approximatifs. Les zéros peuvent signaler des données manquantes ; la graisse est supposée fractionnaire à l'origine. L'importation du sommeil, de la VFC, de l'oxygène et du pouls quotidien n'est pas validée. Les distances GPS et associations peuvent différer ; sports inconnus génériques. Le test v3 de 52 pas a réussi, sans garantir v4 ni les autres mesures. Gardez les sauvegardes. Si XML absent, choisissez l'export HealthData ; un seul export à la fois. Test local : `python -m unittest test_transfer`.

### 5. Relancer un export et résoudre les problèmes

Après une première conversion, lancez ces commandes depuis le dossier de l’outil. Indiquez de nouveaux dossiers de sortie. Remplacez `python3` par `python` sous Windows. Les scripts `fitbit_only.bat` et `wellness_only.bat` ouvrent un sélecteur pour `archive/health.sqlite` et peuvent remplacer les fichiers homonymes dans leurs dossiers par défaut.

```sh
python3 fitbit.py "garmin-v4/archive/health.sqlite" "fitbit-rerun"
python3 wellness.py "garmin-v4/archive/health.sqlite" "wellness-rerun"
python3 health_csv.py "garmin-v4/archive/health.sqlite" "health-csv-rerun"
```

Vérifiez `python --version` ou `python3 --version` si la commande est introuvable. Si le sélecteur échoue, indiquez les chemins explicitement. Dans `report.json`, vérifiez `gps_points` et `heart_rate_points` lorsqu’une activité est dépourvue de parcours ou de fréquence cardiaque. Gardez le dossier des parcours avec le XML extrait.

<a id="it"></a>
## Italiano

### 1. Installazione ed esportazione
Installa Python 3.10 o successivo, con Tkinter per le finestre grafiche. Nessuna dipendenza pip. Su iPhone apri Salute → profilo → Esporta tutti i dati sanitari. Trasferisci lo ZIP sul computer ed estrai lo strumento in una cartella separata. Mantieni privati i dati.

### 2. Avviare la conversione

Estrai `apple-health-transfer-v4.0.1.zip` e apri la cartella che contiene `convert.py`. Su Windows fai doppio clic su `run.bat` e scegli lo ZIP di Apple Salute. Annulla la scelta del file per selezionare una cartella già estratta. Per la riga di comando, apri PowerShell o il terminale nella cartella dello strumento e sostituisci i percorsi di esempio. Mantieni le virgolette se ci sono spazi.

```powershell
python convert.py "C:\Health Data\export.zip" "C:\Health Data\garmin-v4"
```

```sh
python3 convert.py "$HOME/Health Data/export.zip" "$HOME/Health Data/garmin-v4"
```

Scegli una nuova cartella di destinazione fuori dalla cartella di origine. Se ometti la destinazione viene creata una cartella adiacente con data e ora. Lo strumento mostra il percorso. Serve spazio per l’estrazione temporanea, la copia originale e i file generati.

### 3. Importare allenamenti e passi

1. **Allenamenti.** Accedi a [Garmin Connect](https://connect.garmin.com/modern/import) da un browser. Carica un file in `fit/`, apri l’attività e verifica orario di inizio, distanza, percorso e frequenza cardiaca. Se il FIT fallisce, prova il TCX con lo stesso nome. Importa una sola copia per allenamento, inclusi eventuali GPX già caricati.
2. **Passi giornalieri.** Apri `fitbit_import/TEST_Activities.csv` in un editor, annota data e passi, quindi caricalo dalla stessa pagina. Se richiesto, seleziona English, cm/m/km, kg, data `2026-12-31` e formato numerico `1,234.56`. Controlla i passi per quella data. Il file di prova viene creato se l’esportazione contiene un giorno con passi.
3. **Storico.** Se la prova riesce, carica `Activities_YYYY.csv` un anno alla volta ed eventualmente `Body_YYYY.csv` per peso, BMI e grasso corporeo disponibili. Garmin dà precedenza ai propri dati e può rifiutare le date sovrapposte. Garmin documenta gli export Fitbit. I CSV generati qui ne seguono il formato e possono essere utilizzati in locale anche se l’importazione viene rifiutata.

### 4. Risultati e limiti
`fit/` e `tcx/`: allenamenti; `fitbit_import/`: passi, distanza, calorie, piani e misure corporee; `wellness/`: FIT sperimentali e CSV di frequenza cardiaca, sonno, HRV, ossigeno ecc., da non caricare in massa; `health_csv/`: valori e unità originali per tipo con manifesto; `archive/`: esportazione originale e SQLite. I report JSON riportano errori e record saltati. Nessun invio in rete. La distribuzione al minuto e il massimo tra fonti sono approssimativi. Gli zeri possono indicare dati mancanti; il grasso corporeo originale è assunto come frazione. Sonno, HRV, ossigeno e frequenza cardiaca giornaliera non sono verificati per Garmin. Distanze GPS e abbinamenti possono differire; sport ignoti generici. Il test v3 di 52 passi è riuscito, non certifica v4 o altre misure. Conserva i backup. Se manca XML, scegli l'export con radice HealthData, uno alla volta. Test locale: `python -m unittest test_transfer`.

### 5. Rigenerare un export e risolvere i problemi

Una volta completata la conversione, esegui i comandi dalla cartella dello strumento. Scegli nuove cartelle di destinazione e usa `python` al posto di `python3` su Windows. `fitbit_only.bat` e `wellness_only.bat` consentono di scegliere `archive/health.sqlite` e possono sovrascrivere file omonimi nelle cartelle predefinite.

```sh
python3 fitbit.py "garmin-v4/archive/health.sqlite" "fitbit-rerun"
python3 wellness.py "garmin-v4/archive/health.sqlite" "wellness-rerun"
python3 health_csv.py "garmin-v4/archive/health.sqlite" "health-csv-rerun"
```

Se il comando non è disponibile, prova `python --version` o `python3 --version`. Se la finestra di selezione non si apre, usa percorsi espliciti. Quando mancano percorso o battiti, controlla `gps_points` e `heart_rate_points` in `report.json`. Conserva la cartella dei percorsi con l’XML estratto.

<a id="es"></a>
## Español

### 1. Instalación y exportación
Instala Python 3.10 o posterior, con Tkinter para los diálogos. No requiere dependencias pip. En iPhone abre Salud → perfil → Exportar todos los datos de salud. Transfiere el ZIP al ordenador y extrae esta herramienta por separado. Mantén privados los datos.

### 2. Ejecutar la conversión

Extrae `apple-health-transfer-v4.0.1.zip` y abre la carpeta que contiene `convert.py`. En Windows, haz doble clic en `run.bat` y selecciona el ZIP de Apple. Cancela el selector de archivos para elegir una carpeta ya extraída. Para usar comandos, abre PowerShell o la terminal en la carpeta de la herramienta y cambia las rutas de ejemplo. Conserva las comillas en rutas con espacios.

```powershell
python convert.py "C:\Health Data\export.zip" "C:\Health Data\garmin-v4"
```

```sh
python3 convert.py "$HOME/Health Data/export.zip" "$HOME/Health Data/garmin-v4"
```

La carpeta de salida debe ser nueva y quedar fuera de la carpeta de origen. Si se omite, se crea una carpeta contigua con fecha y hora. La herramienta muestra dónde quedó la salida. Reserva espacio para la extracción temporal, la copia del original y los archivos generados.

### 3. Importar entrenamientos y pasos

1. **Entrenamientos.** Inicia sesión en [Garmin Connect](https://connect.garmin.com/modern/import) desde un navegador. Sube un archivo de `fit/`, abre la actividad y comprueba la hora de inicio, la distancia, la ruta y el pulso. Si el FIT falla, prueba el TCX con el mismo nombre. Importa una sola copia de cada entrenamiento, contando también los GPX ya subidos.
2. **Pasos diarios.** Abre `fitbit_import/TEST_Activities.csv` en un editor, anota la fecha y los pasos y súbelo en la misma página. Si se solicita, elige English, cm/m/km, kg, fecha `2026-12-31` y números `1,234.56`. Comprueba los pasos en esa fecha. El archivo de prueba aparece si la exportación contiene algún día con pasos.
3. **Historial.** Si la prueba funciona, sube `Activities_YYYY.csv` por años y, si quieres, `Body_YYYY.csv` para el peso, IMC y grasa disponibles. Garmin prioriza sus datos y puede rechazar fechas superpuestas. Garmin documenta las exportaciones de Fitbit. Los CSV de esta herramienta reproducen su estructura y se pueden conservar para uso local si Garmin los rechaza.

### 4. Resultados y límites
`fit/` y `tcx/`: entrenamientos; `fitbit_import/`: pasos, distancia, calorías, pisos y medidas corporales; `wellness/`: FIT experimental y CSV de pulso, sueño, VFC, oxígeno, etc., sin carga masiva; `health_csv/`: valores y unidades originales por tipo y manifiesto; `archive/`: exportación original y SQLite. Revisa los informes JSON. No se envían datos por red. El reparto por minuto y máximo entre fuentes son aproximados. Los ceros pueden indicar ausencia de datos; la grasa original se supone fraccionaria. Sueño, VFC, oxígeno y pulso diario no están verificados para Garmin. Distancias GPS y asociaciones pueden variar; deportes desconocidos genéricos. La prueba v3 de 52 pasos funcionó, sin certificar v4 ni otras métricas. Conserva copias. Si falta XML, selecciona el export con raíz HealthData, uno cada vez. Prueba local: `python -m unittest test_transfer`.

### 5. Repetir una exportación y solucionar problemas

Tras convertir los datos, ejecuta desde la carpeta de la herramienta los comandos siguientes con destinos nuevos. Usa `python` en lugar de `python3` en Windows. `fitbit_only.bat` y `wellness_only.bat` permiten seleccionar `archive/health.sqlite` y pueden sobrescribir archivos con el mismo nombre en sus destinos predeterminados.

```sh
python3 fitbit.py "garmin-v4/archive/health.sqlite" "fitbit-rerun"
python3 wellness.py "garmin-v4/archive/health.sqlite" "wellness-rerun"
python3 health_csv.py "garmin-v4/archive/health.sqlite" "health-csv-rerun"
```

Si el comando no aparece, prueba `python --version` o `python3 --version`. Si falla el selector, indica las rutas completas. Cuando falte el mapa o el pulso, revisa `gps_points` y `heart_rate_points` en `report.json`. Conserva la carpeta de rutas junto al XML ya extraído.

<a id="de"></a>
## Deutsch

### 1. Installation und Export
Installiere Python ab 3.10 mit Tkinter für grafische Dialoge. Keine pip-Abhängigkeiten. Öffne auf dem iPhone Health → Profil → Alle Gesundheitsdaten exportieren. Übertrage die ZIP-Datei und entpacke dieses Werkzeug separat. Gesundheitsdaten privat halten.

### 2. Konvertierung starten

Entpacke `apple-health-transfer-v4.0.1.zip` und öffne den Ordner mit `convert.py`. Unter Windows öffnest du `run.bat` per Doppelklick und wählst die Apple-ZIP. Brich die Dateiauswahl ab, um einen entpackten Ordner auszuwählen. Für die Befehlszeile öffnest du PowerShell oder das Terminal im Programmordner und ersetzt die Beispielpfade. Behalte die Anführungszeichen bei Leerzeichen im Pfad.

```powershell
python convert.py "C:\Health Data\export.zip" "C:\Health Data\garmin-v4"
```

```sh
python3 convert.py "$HOME/Health Data/export.zip" "$HOME/Health Data/garmin-v4"
```

Der Ausgabeordner muss neu sein und außerhalb des Eingabeordners liegen. Ohne Zielpfad wird ein benachbarter Ordner mit Zeitstempel erstellt. Das Programm zeigt das Ziel an. Plane Speicher für die temporäre Entpackung, die Kopie des Originals und die Ausgabedateien ein.

### 3. Trainingseinheiten und Schritte importieren

1. **Trainingseinheiten.** Melde dich im Browser bei [Garmin Connect](https://connect.garmin.com/modern/import) an. Lade eine Datei aus `fit/` hoch. Öffne die Aktivität und prüfe Startzeit, Distanz, Route und Herzfrequenzkurve. Scheitert FIT, probiere die gleichnamige TCX-Datei. Importiere jede Aktivität einmal und berücksichtige bereits hochgeladene GPX-Dateien.
2. **Tagesschritte.** Öffne `fitbit_import/TEST_Activities.csv` im Texteditor und merke dir Datum und Schrittzahl. Lade die Datei auf derselben Seite hoch. Wähle bei Bedarf English, cm/m/km, kg, Datum `2026-12-31` und Zahlenformat `1,234.56`. Prüfe die Schritte für genau diesen Tag. Die Testdatei entsteht, wenn der Export einen Tag mit Schritten enthält.
3. **Verlauf.** Wenn der Test klappt, lade `Activities_YYYY.csv` jahresweise hoch und optional `Body_YYYY.csv` für Gewicht und vorhandene BMI- und Körperfettwerte. Garmin bevorzugt eigene Daten und kann überlappende Tage ablehnen. Garmin dokumentiert Fitbit-Exporte. Die hier erzeugten CSVs folgen diesem Format und bleiben bei einer Ablehnung lokal nutzbar.

### 4. Ergebnisse und Grenzen
`fit/` und `tcx/`: Aktivitäten; `fitbit_import/`: Schritte, Distanz, Kalorien, Stockwerke und Körperwerte; `wellness/`: experimentelle FIT und CSV für Herzfrequenz, Schlaf, HRV, Sauerstoff usw., nicht gesammelt hochladen; `health_csv/`: Originalwerte und Einheiten je Typ mit Manifest; `archive/`: Originalexport und SQLite. JSON-Berichte zeigen Fehler und übersprungene Datensätze. Keine Netzwerkübertragung. Minutenverteilung und Maximum zwischen Quellen sind Näherungen. Nullwerte können fehlende Daten bedeuten; Körperfett wird ursprünglich als Bruchteil angenommen. Schlaf, HRV, Sauerstoff und Tagespuls sind für Garmin nicht validiert. GPS-Distanzen und Zuordnungen können abweichen; unbekannte Sportarten generisch. Der v3-Test mit 52 Schritten war erfolgreich, zertifiziert aber weder v4 noch andere Werte. Backups behalten. Bei fehlendem XML den Export mit HealthData-Wurzel wählen, jeweils nur einen. Lokaler Test: `python -m unittest test_transfer`.

### 5. Einzelne Exporte wiederholen und Fehler beheben

Führe nach der Konvertierung die folgenden Befehle im Programmordner aus. Verwende neue Ausgabeordner und unter Windows `python` statt `python3`. Mit `fitbit_only.bat` und `wellness_only.bat` kannst du `archive/health.sqlite` auswählen. Die Skripte können gleichnamige Dateien in ihren Standardordnern überschreiben.

```sh
python3 fitbit.py "garmin-v4/archive/health.sqlite" "fitbit-rerun"
python3 wellness.py "garmin-v4/archive/health.sqlite" "wellness-rerun"
python3 health_csv.py "garmin-v4/archive/health.sqlite" "health-csv-rerun"
```

Prüfe bei einem fehlenden Befehl `python --version` oder `python3 --version`. Falls die Dateiauswahl ausfällt, gib die Pfade direkt an. Suche bei fehlender Karte oder Herzfrequenz in `report.json` nach `gps_points` und `heart_rate_points`. Lass den Routenordner beim entpackten XML.

<a id="ja"></a>
## 日本語

### 1. インストールとエクスポート
Python 3.10 以上をインストールします。GUI には Tkinter が必要です。pip の追加依存関係はありません。iPhone のヘルスケア → プロフィール → すべてのヘルスケアデータを書き出す、から ZIP を PC に転送します。本ツールは別のフォルダーに展開し、健康データは公開しないでください。

### 2. 変換を実行する

`apple-health-transfer-v4.0.1.zip` を展開し、`convert.py` のあるフォルダーを開きます。Windows では `run.bat` をダブルクリックし、Apple の ZIP を選択します。ファイル選択をキャンセルすると展開済みフォルダーを指定できます。コマンドを使う場合は、ツールのフォルダーで PowerShell またはターミナルを開き、例のパスを置き換えます。空白を含むパスは引用符で囲みます。

```powershell
python convert.py "C:\Health Data\export.zip" "C:\Health Data\garmin-v4"
```

```sh
python3 convert.py "$HOME/Health Data/export.zip" "$HOME/Health Data/garmin-v4"
```

出力先には、入力フォルダーの外にある未作成のフォルダーを指定します。省略すると入力の隣に日時付きのフォルダーを作成します。出力先は画面に表示されます。一時展開、元データのコピー、生成ファイルに必要な空き容量を確保してください。

### 3. ワークアウトと歩数を取り込む

1. **ワークアウト。** ブラウザーで [Garmin Connect のインポート画面](https://connect.garmin.com/modern/import) にログインし、`fit/` から一つアップロードします。開始時刻、距離、経路、心拍グラフを確認します。FIT が失敗した場合は同じファイル名の TCX を試します。アップロード済みの GPX も含め、同じ運動は一度だけ取り込みます。
2. **日別歩数。** `fitbit_import/TEST_Activities.csv` をエディターで開き、日付と歩数を控えてから同じページでアップロードします。設定を求められたら English、cm/m/km、kg、日付 `2026-12-31`、数値 `1,234.56` を選びます。該当日の歩数を確認します。テストファイルは歩数のある日がある場合に生成されます。
3. **残りの履歴。** テストが成功したら `Activities_YYYY.csv` を年ごとに取り込みます。必要に応じて `Body_YYYY.csv` で体重と記録済みの BMI・体脂肪率を取り込みます。Garmin のデータが優先され、日付が重なると取り込みに失敗する場合があります。Garmin の公式手順は Fitbit からの出力が対象です。本ツールの CSV は同じ構造を用いており、取り込めない場合もローカルで使えます。

### 4. 出力と制限
`fit/` と `tcx/` は運動、`fitbit_import/` は歩数・距離・カロリー・階数・身体指標、`wellness/` は実験的 FIT と心拍・睡眠・HRV・酸素等の CSV（一括アップロード不可推奨）、`health_csv/` は種類別の元の値・単位と一覧、`archive/` は元データと SQLite です。JSON レポートでエラーを確認します。ネット送信はありません。分単位配分とソース間の最大値は近似です。ゼロは欠測の可能性があり、体脂肪の元値は割合と仮定します。睡眠・HRV・酸素・終日心拍の Garmin 取り込みは未検証です。GPS 距離や対応付けは異なる場合があり、不明な運動は汎用分類です。v3 の52歩テストは成功しましたが、v4 や他の指標を保証しません。バックアップを保持してください。XML がない場合は HealthData をルートに持つエクスポートを一つ選択します。ローカルテスト：`python -m unittest test_transfer`。

### 5. 個別の再出力とトラブル対応

初回変換後、ツールのフォルダーで次のコマンドを実行します。新しい出力先を指定し、Windows では `python3` を `python` に置き換えます。`fitbit_only.bat` と `wellness_only.bat` では `archive/health.sqlite` を選択できます。既定の出力先にある同名ファイルは上書きされる場合があります。

```sh
python3 fitbit.py "garmin-v4/archive/health.sqlite" "fitbit-rerun"
python3 wellness.py "garmin-v4/archive/health.sqlite" "wellness-rerun"
python3 health_csv.py "garmin-v4/archive/health.sqlite" "health-csv-rerun"
```

コマンドが見つからない場合は `python --version` または `python3 --version` を確認します。選択画面が開かない場合はパスを直接指定します。経路や心拍がない場合は `report.json` の `gps_points` と `heart_rate_points` を確認します。展開した XML と同じ場所に経路フォルダーを残してください。

<a id="ru"></a>
## Русский

### 1. Установка и экспорт
Установите Python 3.10 или новее с Tkinter для графических диалогов. Зависимости pip не нужны. На iPhone откройте «Здоровье» → профиль → экспорт всех данных здоровья. Перенесите ZIP на компьютер, распакуйте инструмент отдельно. Не публикуйте медицинские данные.

### 2. Запустить конвертацию

Распакуйте `apple-health-transfer-v4.0.1.zip` и откройте папку с `convert.py`. В Windows запустите `run.bat` двойным щелчком и выберите архив Apple. Отмените выбор файла, чтобы указать распакованную папку. Для работы через командную строку откройте PowerShell или терминал в папке программы и укажите свои пути. Сохраните кавычки, если в путях есть пробелы.

```powershell
python convert.py "C:\Health Data\export.zip" "C:\Health Data\garmin-v4"
```

```sh
python3 convert.py "$HOME/Health Data/export.zip" "$HOME/Health Data/garmin-v4"
```

Папка результата должна быть новой и находиться за пределами исходной папки. Если путь не указан, программа создаст соседнюю папку с отметкой времени и покажет её путь. Оставьте место для временной распаковки, копии исходных данных и результата.

### 3. Импортировать тренировки и шаги

1. **Тренировки.** Войдите в [Garmin Connect](https://connect.garmin.com/modern/import) через браузер. Загрузите один файл из `fit/`. Откройте тренировку и проверьте время начала, дистанцию, маршрут и график пульса. Если FIT не загрузился, попробуйте одноимённый TCX. Загружайте каждую тренировку один раз с учётом уже импортированных GPX.
2. **Шаги за день.** Откройте `fitbit_import/TEST_Activities.csv` в текстовом редакторе и запишите дату и число шагов. Загрузите файл на той же странице. Если потребуется, выберите English, см/м/км, кг, дату `2026-12-31` и формат чисел `1,234.56`. Сверьте шаги за указанную дату. Тестовый файл создаётся, если в исходных данных есть день с ненулевым числом шагов.
3. **История.** После успешной проверки загрузите `Activities_YYYY.csv` по годам, а при необходимости — `Body_YYYY.csv` с весом, доступными ИМТ и долей жира. Garmin отдаёт приоритет собственным данным и может отклонить даты, за которые уже есть записи. Документация Garmin описывает экспорт Fitbit. Созданные здесь CSV повторяют его структуру и пригодны для локального использования при отказе.

### 4. Результаты и ограничения
`fit/` и `tcx/` — тренировки; `fitbit_import/` — шаги, дистанция, калории, этажи и параметры тела; `wellness/` — экспериментальные FIT и CSV пульса, сна, ВСР, кислорода и др., не загружайте массово; `health_csv/` — исходные значения и единицы по типам с манифестом; `archive/` — исходный экспорт и SQLite. Ошибки и пропуски в JSON-отчётах. Передачи по сети нет. Распределение по минутам и максимум между источниками приблизительны. Нули могут означать отсутствие данных; исходный жир предполагается долей. Импорт сна, ВСР, кислорода и суточного пульса не проверен. GPS-дистанции и сопоставления могут отличаться; неизвестные виды спорта обобщаются. Тест v3 на 52 шага успешен, но не гарантирует v4 или другие показатели. Храните резервные копии. Если XML не найден, выберите экспорт с корнем HealthData, по одному. Локальный тест: `python -m unittest test_transfer`.

### 5. Повторить экспорт и устранить ошибки

После первой конвертации запустите следующие команды из папки программы. Укажите новые выходные папки, а в Windows замените `python3` на `python`. Скрипты `fitbit_only.bat` и `wellness_only.bat` позволяют выбрать `archive/health.sqlite` и могут перезаписать одноимённые файлы в папках по умолчанию.

```sh
python3 fitbit.py "garmin-v4/archive/health.sqlite" "fitbit-rerun"
python3 wellness.py "garmin-v4/archive/health.sqlite" "wellness-rerun"
python3 health_csv.py "garmin-v4/archive/health.sqlite" "health-csv-rerun"
```

Если команда не найдена, проверьте `python --version` или `python3 --version`. Если окно выбора не открывается, передайте пути явно. При отсутствии маршрута или пульса проверьте `gps_points` и `heart_rate_points` в `report.json`. Сохраняйте папку маршрутов рядом с распакованным XML.

## Official references

- [Apple Health export instructions](https://support.apple.com/en-by/guide/iphone/iph5ede58c3d/ios)
- [Garmin manual activity uploads](https://support.garmin.com/en-US/?faq=Ht3ZP52Kju075uKvqTqu99)
- [Garmin Fitbit import instructions](https://support.garmin.com/en-US/?faq=HfJ4xPchdD3cmZ2qtDpOR8)
