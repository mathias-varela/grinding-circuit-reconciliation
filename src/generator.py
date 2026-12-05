"""Generate simulated hourly data for a ball mill-hydrocyclone circuit."""
# --- 1. Imports ---
import numpy as np
import pandas as pd

# --- 2. Nominal parameters (design basis) ---
# Time: start date, number of days, random seed
START_DATE = "2027-01-01"  # start of the simulation (starts with ore A)
START_DATE_ORE_B = "2027-01-31"
START_DATE_ORE_C = "2027-03-02"
DAYS_SIMULATED = 90
STOCKPILE_BLENDING_WINDOW_HOURS = 24  # hours of feed blended in the stockpile (assumption)
RANDOM_SEED = 42
# Ore and energy: Wi, F80, P80, mill power, specific gravity
WI_ORE_A_KWH_T = 13.5 
WI_ORE_B_KWH_T = 15.5
WI_ORE_C_KWH_T = 12.0
F80_UM = 2500
P80_UM = 150
BALLMILL_POWER_DRAW_KW = 8600
INSTRUMENT_SG = 2.7  # SG configured in the mass flowmeter; not updated when ore B arrives.
SG_ORE_A = 2.7
SG_ORE_B = 2.8
SG_ORE_C = 2.7
WI_VARIABILITY_STD_KWH_T = 0.4  # sigma, assumption
WI_AUTOCORRELATION_PER_HOUR = 0.97  # phi, assumption
# Circuit: circulating load, % solids of U, O and M
NOMINAL_CIRCULATING_LOAD_PCT = 300
SOLIDS_UNDERFLOW_PCT = 75
SOLIDS_OVERFLOW_PCT = 35
SOLIDS_BALLMILL_DISCHARGE_PCT = 72
NOMINAL_CYCLONE_FEED_PRESSURE_KPA = 60
WATER_DENSITY_T_M3 = 1.0
# Instruments: added in the noise session

# --- 3. Time index ---
def make_time_index(start_date, days_simulated):
    """Return an hourly time index covering the given number of days."""
    n_hours = days_simulated * 24
    time_index = pd.date_range(start=start_date, periods=n_hours, freq="h")
    return time_index

# --- 4. Event schedule: ore type and degraded period ---   (session: Wi)
def make_ore_schedule(time_index):
    """Return the ore type, base and blended Wi and SG for each hour."""
    schedule = pd.DataFrame(index=time_index)
    # Ore A from the start of the simulation
    # ore_type labels the ore entering the stockpile (the blended Wi lags by up to 24 h)
    schedule["ore_type"] = "A"
    schedule["wi_base_kwh_t"] = WI_ORE_A_KWH_T
    schedule["sg_base"] = SG_ORE_A

    # Ore B from its start date (overwritten later by ore C)
    schedule.loc[START_DATE_ORE_B:, "ore_type"] = "B"
    schedule.loc[START_DATE_ORE_B:, "wi_base_kwh_t"] = WI_ORE_B_KWH_T
    schedule.loc[START_DATE_ORE_B:, "sg_base"] = SG_ORE_B

    # Ore C from its start date to the end of the simulation
    schedule.loc[START_DATE_ORE_C:, "ore_type"] = "C"
    schedule.loc[START_DATE_ORE_C:, "wi_base_kwh_t"] = WI_ORE_C_KWH_T
    schedule.loc[START_DATE_ORE_C:, "sg_base"] = SG_ORE_C

    # Stockpile blending: moving average of the last STOCKPILE_BLENDING_WINDOW_HOURS
    # hours of feed, so ore changes appear as gradual transitions instead of steps
    schedule["wi_blend_kwh_t"] = schedule["wi_base_kwh_t"].rolling(window=STOCKPILE_BLENDING_WINDOW_HOURS, min_periods=1).mean()
    schedule["sg_true"] = schedule["sg_base"].rolling(window=STOCKPILE_BLENDING_WINDOW_HOURS, min_periods=1).mean()

    return schedule
# --- 5. True values: Wi -> W -> F -> solids -> water -> pulp -> pressure ---   (sessions: Bond, balance)
def add_ore_variability(schedule, rng):
    """Add autocorrelated ore variability (AR(1)) to the blended Wi."""
    n_hours = len(schedule)

    # Size of the hourly push, derived from the total variability and the memory
    sigma_eps = WI_VARIABILITY_STD_KWH_T * np.sqrt(1- WI_AUTOCORRELATION_PER_HOUR**2)

    # Random pushes for every hour
    pushes = rng.normal(loc=0.0, scale=sigma_eps, size=n_hours)

    # Deviation from the blended Wi; starts at zero
    deviation = np.zeros(n_hours)
    for t in range(1, n_hours):
        deviation[t] = WI_AUTOCORRELATION_PER_HOUR * deviation[t - 1] + pushes[t]

    schedule["wi_true_kwh_t"] = schedule["wi_blend_kwh_t"] + deviation

    return schedule
# --- 6. Measurement noise ---   (session: noise)
# --- 7. Save true_values.csv and measured_values.csv ---   (session: save)

if __name__ == "__main__":
    rng = np.random.default_rng(RANDOM_SEED)
    time_index = make_time_index(START_DATE, DAYS_SIMULATED)
    schedule = make_ore_schedule(time_index)
    schedule = add_ore_variability(schedule, rng)

    # Short summary; detailed checks will become pytest tests
    print(f"Simulated hours: {len(schedule)} ({schedule.index[0]} to {schedule.index[-1]})")
    print(schedule.groupby("ore_type")["wi_true_kwh_t"].agg(["count", "mean", "std"]).round(2))