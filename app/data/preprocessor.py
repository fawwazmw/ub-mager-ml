import pandas as pd
import psycopg2
from datetime import datetime, timedelta
from app.config import settings


def get_db_connection():
    return psycopg2.connect(settings.database_url)


def fetch_ride_history(days: int = 30) -> pd.DataFrame:
    since = datetime.now() - timedelta(days=days)

    query = """
        SELECT
            requested_at,
            status,
            pickup_lat,
            pickup_lng,
            pickup_zone,
            dropoff_zone,
            vehicle_type,
            total_fare,
            surge_multiplier
        FROM rides
        WHERE requested_at >= %s AND deleted_at IS NULL
        ORDER BY requested_at ASC
    """

    try:
        conn = get_db_connection()
        df = pd.read_sql(query, conn, params=[since])
        conn.close()
        return df
    except Exception:
        return pd.DataFrame()


def aggregate_hourly_demand(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["ds", "y"])

    df["requested_at"] = pd.to_datetime(df["requested_at"])
    df["hour"] = df["requested_at"].dt.floor("h")

    hourly = df.groupby("hour").size().reset_index(name="count")
    hourly.columns = ["ds", "y"]

    return hourly


def aggregate_zone_demand(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["zone", "count", "hour"])

    df["requested_at"] = pd.to_datetime(df["requested_at"])
    df["hour"] = df["requested_at"].dt.hour

    zone_demand = df.groupby(["pickup_zone", "hour"]).size().reset_index(name="count")
    zone_demand.columns = ["zone", "hour", "count"]

    return zone_demand


def get_current_supply_demand() -> dict:
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM rides WHERE status = 'SEARCHING' AND deleted_at IS NULL")
        searching = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM driver_profiles WHERE is_online = true AND is_available = true AND deleted_at IS NULL")
        available_drivers = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM rides WHERE status NOT IN ('COMPLETED', 'CANCELLED') AND deleted_at IS NULL")
        active_rides = cur.fetchone()[0]

        conn.close()

        return {
            "searching_rides": searching,
            "available_drivers": available_drivers,
            "active_rides": active_rides,
        }
    except Exception:
        return {
            "searching_rides": 0,
            "available_drivers": 0,
            "active_rides": 0,
        }
