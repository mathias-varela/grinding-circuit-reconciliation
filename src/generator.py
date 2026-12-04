"""Generate simulated hourly data for a ball mill-hydrocyclone circuit"""
# --- 1. Imports ---
import numpy as np
import pandas as pd

# --- 2. Nominal parameters (design basis) ---
# Time: start date, number of days, random seed
START_DATE = "2027-01-01"
DAYS_SIMULATED = 90
RANDOM_SEED = 42
# Ore and energy: Wi, F80, P80, mill power, specific gravity
NOMINAL_WI_KWH_T = 13.5 
F80_UM = 2500
P80_UM = 150
BALLMILL_POWER_DRAW_KW = 8600
NOMINAL_ORE_SPECIFIC_GRAVITY = 2.7
WATER_DENSITY_T_M3 = 1.0
# Circuit: circulating load, % solids of U, O and M
NOMINAL_CIRCULATING_LOAD_PCT = 300
SOLIDS_UNDERFLOW_PCT = 75
SOLIDS_OVERFLOW_PCT = 35
SOLIDS_BALLMILL_DISCHARGE_PCT = 72
NOMINAL_CYCLONE_FEED_PRESSURE_KPA = 60
# Instruments: added in the noise session


# --- 3. Time index ---
# def make_time_index(...):


# --- 4. Event schedule: ore type and degraded period ---   (session: Wi)
# --- 5. True values: Wi -> W -> F -> solids -> water -> pulp -> pressure ---   (sessions: Bond, balance)
# --- 6. Measurement noise ---   (session: noise)
# --- 7. Save true_values.csv and measured_values.csv ---   (session: save)