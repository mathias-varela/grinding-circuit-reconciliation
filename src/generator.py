"""Generate simulated hourly data for a ball mill-hydrocyclone circuit."""
# --- 1. Imports ---
import numpy as np
import pandas as pd

# --- 2. Nominal parameters (design basis) ---
# Time: start date, number of days, random seed
START_DATE = "2027-01-01" #start of the simulation (starts with ore A)
START_DATE_ORE_B = "2027-01-31"
START_DATE_ORE_C = "2027-03-02"
DAYS_SIMULATED = 90
RANDOM_SEED = 42
# Ore and energy: Wi, F80, P80, mill power, specific gravity
WI_ORE_A_KWH_T = 13.5 
WI_ORE_B_KWH_T = 15.5
WI_ORE_C_KWH_T = 12.0
F80_UM = 2500
P80_UM = 150
BALLMILL_POWER_DRAW_KW = 8600
INSTRUMENT_SG = 2.7 #SG configured in the mass flowmeter; not updated when ore B arrives.
SG_ORE_A = 2.7
SG_ORE_B = 2.8
SG_ORE_C = 2.7
WATER_DENSITY_T_M3 = 1.0
# Circuit: circulating load, % solids of U, O and M
NOMINAL_CIRCULATING_LOAD_PCT = 300
SOLIDS_UNDERFLOW_PCT = 75
SOLIDS_OVERFLOW_PCT = 35
SOLIDS_BALLMILL_DISCHARGE_PCT = 72
NOMINAL_CYCLONE_FEED_PRESSURE_KPA = 60
# Instruments: added in the noise session

# --- 3. Time index ---
def make_time_index(start_date, days_simulated):
    """Return an hourly time index covering the given number of days."""
    n_hours = days_simulated * 24
    time_index = pd.date_range(start=start_date, periods=n_hours, freq="h")
    return time_index

# --- 4. Event schedule: ore type and degraded period ---   (session: Wi)
def make_ore_schedule(time_index):
    """Return the ore type, base Wi and true specific gravity for each hour."""
    schedule = pd.DataFrame(index=time_index)
    # Ore A from the start of the simulation
    schedule["ore_type"] = "A"
    schedule["wi_base_kwh_t"] = WI_ORE_A_KWH_T
    schedule["sg_true"] = SG_ORE_A

    # Ore B from its start date (overwritten later by ore C)
    schedule.loc[START_DATE_ORE_B:, "ore_type"] = "B"
    schedule.loc[START_DATE_ORE_B:, "wi_base_kwh_t"] = WI_ORE_B_KWH_T
    schedule.loc[START_DATE_ORE_B:, "sg_true"] = SG_ORE_B

    # Ore C from its start date to the end of the simulation
    schedule.loc[START_DATE_ORE_C:, "ore_type"] = "C"
    schedule.loc[START_DATE_ORE_C:, "wi_base_kwh_t"] = WI_ORE_C_KWH_T
    schedule.loc[START_DATE_ORE_C:, "sg_true"] = SG_ORE_C

    return schedule
# --- 5. True values: Wi -> W -> F -> solids -> water -> pulp -> pressure ---   (sessions: Bond, balance)
# --- 6. Measurement noise ---   (session: noise)
# --- 7. Save true_values.csv and measured_values.csv ---   (session: save)

if __name__ == "__main__":
    time_index = make_time_index(START_DATE, DAYS_SIMULATED)
    print(len(time_index))
    print(time_index[0])
    print(time_index[-1])
    print(time_index[720])
    schedule= make_ore_schedule(time_index)
      # Hours per ore type (expected: 720 each)
    print(schedule["ore_type"].value_counts())

    # Ore A -> B transition (expected: change at 2027-01-31 00:00)
    print(schedule.loc["2027-01-30 22:00":"2027-01-31 01:00"])

    # Column data types (Wi and SG must be numeric)
    print(schedule.dtypes)