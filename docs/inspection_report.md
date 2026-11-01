# Inspection report (MIMIC-IV demo)

## Files and checksums (fingerprints of the files)

admissions.csv.gz  910b9f160ffdf1e08ea673585393f347c773ccc87d66875c627584a903ae8493
icustays.csv.gz    e05e81aa52a3022e522b6832a898101a69b84e64c17bb344d819e458d5bc21b3
labevents.csv.gz   d51a4cf1ea63245abe7d544b0d50a928e9ee2ec5eb9a5ce85500aed0bd6c6dfc
emar.csv.gz        f14a4b5597abcc2e8d62d291c7839347ef6260d4c548ea534ab62df6b2f49adc
d_labitems.csv.gz  72ea5f020469fd24543bd98ab3bd0a4f645a5a4b7802d9d52af20d736f9d76db

## Number of rows

table_name   rows
admissions    275
  icustays    140
 labevents 107727
      emar  35835
d_labitems   1622

## admissions: columns, first/last value, % empty

         column_name column_type                    min                      max  null_percentage
          subject_id      BIGINT               10000032                 10040025             0.00
             hadm_id      BIGINT               20044587                 29974575             0.00
           admittime   TIMESTAMP    2110-04-11 15:08:00      2201-12-11 12:00:00             0.00
           dischtime   TIMESTAMP    2110-04-14 15:00:00      2201-12-17 13:45:00             0.00
           deathtime   TIMESTAMP    2111-11-15 17:20:00      2201-07-13 23:27:00            94.55
      admission_type     VARCHAR AMBULATORY OBSERVATION                   URGENT             0.00
   admit_provider_id     VARCHAR                 P00P3O                   P99YFT             0.00
  admission_location     VARCHAR        CLINIC REFERRAL    WALK-IN/SELF REFERRAL             0.00
  discharge_location     VARCHAR         ACUTE HOSPITAL SKILLED NURSING FACILITY            15.27
           insurance     VARCHAR               Medicaid                    Other             0.00
            language     VARCHAR                      ?                  ENGLISH             0.00
      marital_status     VARCHAR               DIVORCED                  WIDOWED             4.36
                race     VARCHAR BLACK/AFRICAN AMERICAN   WHITE - OTHER EUROPEAN             0.00
           edregtime   TIMESTAMP    2110-11-30 04:45:00      2201-10-30 10:48:00            33.82
           edouttime   TIMESTAMP    2110-11-30 08:03:00      2201-10-30 12:25:00            33.82
hospital_expire_flag      BIGINT                      0                        1             0.00

## icustays: columns, first/last value, % empty

   column_name column_type                                          min                 max  null_percentage
    subject_id      BIGINT                                     10000032            10040025              0.0
       hadm_id      BIGINT                                     20044587            29974575              0.0
       stay_id      BIGINT                                     30057454            39880770              0.0
first_careunit     VARCHAR Cardiac Vascular Intensive Care Unit (CVICU) Trauma SICU (TSICU)              0.0
 last_careunit     VARCHAR Cardiac Vascular Intensive Care Unit (CVICU) Trauma SICU (TSICU)              0.0
        intime   TIMESTAMP                          2110-04-11 15:52:22 2201-12-11 20:11:52              0.0
       outtime   TIMESTAMP                          2110-04-12 23:59:56 2201-12-13 18:29:00              0.0
           los      DOUBLE                          0.02372685185185185  20.528680555555557              0.0

## labevents: columns, first/last value, % empty

      column_name column_type                                                                                                                                             min                    max  null_percentage
      labevent_id      BIGINT                                                                                                                                               1                 474464             0.00
       subject_id      BIGINT                                                                                                                                        10000032               10040025             0.00
          hadm_id      BIGINT                                                                                                                                        20044587               29974575            26.38
      specimen_id      BIGINT                                                                                                                                             849               99985495             0.00
           itemid      BIGINT                                                                                                                                           50801                  53153             0.00
order_provider_id     VARCHAR                                                                                                                                          P00H5D                 P99YFT            84.38
        charttime   TIMESTAMP                                                                                                                             2110-04-08 11:11:00    2202-08-26 14:00:00             0.00
        storetime   TIMESTAMP                                                                                                                             2110-04-08 17:49:00    2202-08-26 14:13:00             0.92
            value     VARCHAR                                                                                                                                               -                    ___             8.90
         valuenum      DOUBLE                                                                                                                                          -780.0               169000.0            11.59
         valueuom     VARCHAR                                                                                                                                                                  units            13.03
  ref_range_lower      DOUBLE                                                                                                                                             0.0                 2200.0            17.38
  ref_range_upper      DOUBLE                                                                                                                                             0.0               100000.0            17.38
             flag     VARCHAR                                                                                                                                        abnormal               abnormal            62.61
         priority     VARCHAR                                                                                                                                         ROUTINE                   STAT             8.66
         comments     VARCHAR .  In Ambulatory patients with low pre-test probability (Wells criteria),.  D-Dimer < 500 can be used to exclude venous thromboembolic disease. sl toxic granulations.            82.87

## emar: columns, first/last value, % empty

      column_name column_type                 min                       max  null_percentage
       subject_id      BIGINT            10000032                  10040025             0.00
          hadm_id      BIGINT            20093566                  29974575             2.81
          emar_id     VARCHAR         10000032-10              10040025-999             0.00
         emar_seq      BIGINT                   2                      3920             0.00
           poe_id     VARCHAR        10000032-103              10040025-999             0.00
      pharmacy_id      BIGINT                1604                  99998226            18.04
enter_provider_id     VARCHAR              P00SP9                    P99GBB            91.80
        charttime   TIMESTAMP 2113-07-17 15:30:00       2201-12-17 08:12:00             0.00
       medication     VARCHAR          ALPRAZolam                venetoclax             4.40
        event_txt     VARCHAR   in Other Location Stopped in Other Location             0.87
     scheduletime   TIMESTAMP 2075-03-02 00:00:00       2201-12-17 08:12:00             0.04
        storetime   TIMESTAMP 2113-07-17 15:30:00       2201-12-17 08:17:00             0.00

## d_labitems: columns, first/last value, % empty

column_name column_type       min        max  null_percentage
     itemid      BIGINT     50801      53154             0.00
      label     VARCHAR                 wbcp             0.18
      fluid     VARCHAR   Ascites      Urine             0.00
   category     VARCHAR Blood Gas Hematology             0.00

## emar status values (column event_txt)

                              event_txt  how_often
                           Administered      23105
                                Flushed       2848
                              Not Given       2486
                              Confirmed       2090
                            Not Flushed       1138
            Not Given per Sliding Scale        908
                                Started        550
                               Assessed        456
                                Stopped        332
                                    NaN        311
                              Hold Dose        187
                   Delayed Administered        185
        Administered Bolus from IV Drip        181
                                Applied        171
                  Stopped - Unscheduled        167
                                Removed        153
                Infusion Reconciliation        131
                            Not Applied         66
                              Restarted         59
                      in Other Location         51
                          Not Confirmed         44
                            Not Started         35
                    Stopped As Directed         26
              Stopped in Other Location         21
                   Partial Administered         20
                               Delayed          19
                            Not Stopped         16
         Administered in Other Location         15
              Flushed in Other Location         10
         Removed Existing / Applied New          7
                           Not Assessed          7
              Started in Other Location          6
                      Delayed Confirmed          6
                        Delayed Started          5
                            Not Removed          5
                        Delayed Flushed          5
Stopped - Unscheduled in Other Location          4
       Infusion Reconciliation Not Done          3
                       Delayed Assessed          1
                                   Read          1
            Confirmed in Other Location          1
              Applied in Other Location          1
                        Delayed Stopped          1
                            Rate Change          1

## Lab events without an admission

 all_lab_events  without_hadm_id
         107727            28420

## LOINC codes

Columns of d_labitems: itemid, label, fluid, category
RESULT: d_labitems has NO LOINC column.

## ICU stays

 admissions  admissions_with_icu_stay
        275                       128