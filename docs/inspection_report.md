# Inspection report (MIMIC-IV demo)

## Files and checksums

- admissions: data/raw/demo/admissions.csv.gz  SHA-256 910b9f160ffdf1e08ea673585393f347c773ccc87d66875c627584a903ae8493
- icustays: data/raw/demo/icustays.csv.gz  SHA-256 e05e81aa52a3022e522b6832a898101a69b84e64c17bb344d819e458d5bc21b3
- labevents: data/raw/demo/labevents.csv.gz  SHA-256 d51a4cf1ea63245abe7d544b0d50a928e9ee2ec5eb9a5ce85500aed0bd6c6dfc
- emar: data/raw/demo/emar.csv.gz  SHA-256 f14a4b5597abcc2e8d62d291c7839347ef6260d4c548ea534ab62df6b2f49adc
- d_labitems: data/raw/demo/d_labitems.csv.gz  SHA-256 72ea5f020469fd24543bd98ab3bd0a4f645a5a4b7802d9d52af20d736f9d76db

## admissions (275 rows)

- subject_id (BIGINT): 0 empty = 0.0%
- hadm_id (BIGINT): 0 empty = 0.0%
- admittime (TIMESTAMP): 0 empty = 0.0%
    dates from 2110-04-11 15:08:00 to 2201-12-11 12:00:00
- dischtime (TIMESTAMP): 0 empty = 0.0%
    dates from 2110-04-14 15:00:00 to 2201-12-17 13:45:00
- deathtime (TIMESTAMP): 260 empty = 94.5%
    dates from 2111-11-15 17:20:00 to 2201-07-13 23:27:00
- admission_type (VARCHAR): 0 empty = 0.0%
- admit_provider_id (VARCHAR): 0 empty = 0.0%
- admission_location (VARCHAR): 0 empty = 0.0%
- discharge_location (VARCHAR): 42 empty = 15.3%
- insurance (VARCHAR): 0 empty = 0.0%
- language (VARCHAR): 0 empty = 0.0%
- marital_status (VARCHAR): 12 empty = 4.4%
- race (VARCHAR): 0 empty = 0.0%
- edregtime (TIMESTAMP): 93 empty = 33.8%
    dates from 2110-11-30 04:45:00 to 2201-10-30 10:48:00
- edouttime (TIMESTAMP): 93 empty = 33.8%
    dates from 2110-11-30 08:03:00 to 2201-10-30 12:25:00
- hospital_expire_flag (BIGINT): 0 empty = 0.0%

## icustays (140 rows)

- subject_id (BIGINT): 0 empty = 0.0%
- hadm_id (BIGINT): 0 empty = 0.0%
- stay_id (BIGINT): 0 empty = 0.0%
- first_careunit (VARCHAR): 0 empty = 0.0%
- last_careunit (VARCHAR): 0 empty = 0.0%
- intime (TIMESTAMP): 0 empty = 0.0%
    dates from 2110-04-11 15:52:22 to 2201-12-11 20:11:52
- outtime (TIMESTAMP): 0 empty = 0.0%
    dates from 2110-04-12 23:59:56 to 2201-12-13 18:29:00
- los (DOUBLE): 0 empty = 0.0%

## labevents (107727 rows)

- labevent_id (BIGINT): 0 empty = 0.0%
- subject_id (BIGINT): 0 empty = 0.0%
- hadm_id (BIGINT): 28420 empty = 26.4%
- specimen_id (BIGINT): 0 empty = 0.0%
- itemid (BIGINT): 0 empty = 0.0%
- order_provider_id (VARCHAR): 90897 empty = 84.4%
- charttime (TIMESTAMP): 0 empty = 0.0%
    dates from 2110-04-08 11:11:00 to 2202-08-26 14:00:00
- storetime (TIMESTAMP): 992 empty = 0.9%
    dates from 2110-04-08 17:49:00 to 2202-08-26 14:13:00
- value (VARCHAR): 9588 empty = 8.9%
- valuenum (DOUBLE): 12481 empty = 11.6%
- valueuom (VARCHAR): 14042 empty = 13.0%
- ref_range_lower (DOUBLE): 18728 empty = 17.4%
- ref_range_upper (DOUBLE): 18728 empty = 17.4%
- flag (VARCHAR): 67452 empty = 62.6%
- priority (VARCHAR): 9329 empty = 8.7%
- comments (VARCHAR): 89273 empty = 82.9%

## emar (35835 rows)

- subject_id (BIGINT): 0 empty = 0.0%
- hadm_id (BIGINT): 1006 empty = 2.8%
- emar_id (VARCHAR): 0 empty = 0.0%
- emar_seq (BIGINT): 0 empty = 0.0%
- poe_id (VARCHAR): 0 empty = 0.0%
- pharmacy_id (BIGINT): 6463 empty = 18.0%
- enter_provider_id (VARCHAR): 32895 empty = 91.8%
- charttime (TIMESTAMP): 0 empty = 0.0%
    dates from 2113-07-17 15:30:00 to 2201-12-17 08:12:00
- medication (VARCHAR): 1576 empty = 4.4%
- event_txt (VARCHAR): 311 empty = 0.9%
- scheduletime (TIMESTAMP): 13 empty = 0.0%
    dates from 2075-03-02 00:00:00 to 2201-12-17 08:12:00
- storetime (TIMESTAMP): 0 empty = 0.0%
    dates from 2113-07-17 15:30:00 to 2201-12-17 08:17:00

## d_labitems (1622 rows)

- itemid (BIGINT): 0 empty = 0.0%
- label (VARCHAR): 3 empty = 0.2%
- fluid (VARCHAR): 0 empty = 0.0%
- category (VARCHAR): 0 empty = 0.0%

## emar status values

- Administered: 23105
- Flushed: 2848
- Not Given: 2486
- Confirmed: 2090
- Not Flushed: 1138
- Not Given per Sliding Scale: 908
- Started: 550
- Assessed: 456
- Stopped: 332
- None: 311
- Hold Dose: 187
- Delayed Administered: 185
- Administered Bolus from IV Drip: 181
- Applied: 171
- Stopped - Unscheduled: 167
- Removed: 153
- Infusion Reconciliation: 131
- Not Applied: 66
- Restarted: 59
-  in Other Location: 51
- Not Confirmed: 44
- Not Started: 35
- Stopped As Directed: 26
- Stopped in Other Location: 21
- Partial Administered: 20
- Delayed : 19
- Not Stopped: 16
- Administered in Other Location: 15
- Flushed in Other Location: 10
- Not Assessed: 7
- Removed Existing / Applied New: 7
- Started in Other Location: 6
- Delayed Confirmed: 6
- Delayed Flushed: 5
- Not Removed: 5
- Delayed Started: 5
- Stopped - Unscheduled in Other Location: 4
- Infusion Reconciliation Not Done: 3
- Read: 1
- Rate Change: 1
- Confirmed in Other Location: 1
- Delayed Assessed: 1
- Delayed Stopped: 1
- Applied in Other Location: 1

## Lab events without an admission

- 28420 of 107727 lab events have no hadm_id (26.4%)

## LOINC codes

- NO LOINC column. Columns are: itemid, label, fluid, category

## ICU stays

- 275 admissions, 128 of them have an ICU stay
