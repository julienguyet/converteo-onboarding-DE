import geopy
from geopy.geocoders import Nominatim
import requests
import psycopg2
import argparse
from dotenv import dotenv_values

parser = argparse.ArgumentParser(
                    prog='WeatherData',
                    description='Retrieves weather data for a given location and then store it in provided Postgres DB instance.',
                    epilog='Happy retrieval')

config = dotenv_values("./.env")
USER = config['POSTGRES_USER']
DB = config['POSTGRES_DB']
PWD = config['POSTGRES_PASSWORD']
HOST = config.get('POSTGRES_HOST', 'localhost')
OPEN_WEATHER_KEY = config['WEATHER_KEY']
CREATE_TABLE = False
DASHLINE = "---" * 15

parser.add_argument("--user", type=str, help="the Postgres user name", default=USER)
parser.add_argument("--db", type=str, help="the Postgres DB to use", default=DB)
parser.add_argument("-pwd", type=str, help="the password to the Postgres DB / user to use", default=PWD)
parser.add_argument("--host", type=str, help="the Postgres host", default=HOST)
parser.add_argument("-api_key", type=str, help="the key to OpenWeather API", default=OPEN_WEATHER_KEY)
parser.add_argument("-create_table", action='store_true', help="create the table on first time script execution")
parser.add_argument("--location", type=str, help="Location to get data for", default="Paris, France")
args = parser.parse_args()

def create_table(host: str= args.host,
                 db: str = args.db,
                 user: str = args.user,
                 pwd: str = args.pwd):

    command = """
        CREATE TABLE IF NOT EXISTS weather_data (
            id SERIAL PRIMARY KEY,
            location_name VARCHAR(100),
            country VARCHAR(10),
            longitude DECIMAL(10, 6),
            latitude DECIMAL(10, 6),
            weather_id INTEGER,
            weather_main VARCHAR(50),
            weather_description VARCHAR(100),
            weather_icon VARCHAR(10),
            temp DECIMAL(5, 2),
            feels_like DECIMAL(5, 2),
            temp_min DECIMAL(5, 2),
            temp_max DECIMAL(5, 2),
            pressure INTEGER,
            humidity INTEGER,
            sea_level INTEGER,
            grnd_level INTEGER,
            visibility INTEGER,
            wind_speed DECIMAL(5, 2),
            wind_deg INTEGER,
            clouds_all INTEGER,
            dt INTEGER,
            sunrise INTEGER,
            sunset INTEGER,
            timezone INTEGER,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
    
    try:
        with psycopg2.connect(host=host, database=db, user=user, password=pwd, sslmode='disable') as conn:
            with conn.cursor() as cur:
                cur.execute(command)
            conn.commit()
        print("Table created successfully!")
    except (psycopg2.DatabaseError, Exception) as error:
        print(f"Error creating table: {error}")

def get_weather(location: geopy.location.Location,
                api_key: str = args.api_key):

    main_url = f"https://api.openweathermap.org/data/2.5/weather?lat={location.latitude}&lon={location.longitude}&appid={api_key}"

    try:
        response = requests.get(main_url, timeout=10)  # Add timeout
        if response.status_code == 200:
            print("Successful, returning response as json.")
            data = response.json()
            return data
        else:
            print(f"Error: {response.status_code}")
            print(response.json())
            return None
    except requests.exceptions.Timeout:
        print("Request timed out. Check your network connection.")
        return None
    except Exception as e:
        print(f"Error making request: {e}")
        return None

def populate_table(data: dict,
                   host: str = args.host,
                   database: str = args.db,
                   user: str = args.user,
                   password: str = args.pwd
                   ):
    
    try:
        with psycopg2.connect(host=host, database=database, user=user, password=password, sslmode='disable') as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                   INSERT INTO weather_data (
                    location_name, country, longitude, latitude,
                    weather_id, weather_main, weather_description, weather_icon,
                    temp, feels_like, temp_min, temp_max,
                    pressure, humidity, sea_level, grnd_level,
                    visibility, wind_speed, wind_deg, clouds_all,
                    dt, sunrise, sunset, timezone
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ''',
                    (
                        data['name'],
                        data['sys']['country'],
                        data['coord']['lon'],
                        data['coord']['lat'],
                        data['weather'][0]['id'],
                        data['weather'][0]['main'],
                        data['weather'][0]['description'],
                        data['weather'][0]['icon'],
                        data['main']['temp'],
                        data['main']['feels_like'],
                        data['main']['temp_min'],
                        data['main']['temp_max'],
                        data['main']['pressure'],
                        data['main']['humidity'],
                        data['main'].get('sea_level'),
                        data['main'].get('grnd_level'),
                        data['visibility'],
                        data['wind']['speed'],
                        data['wind']['deg'],
                        data['clouds']['all'],
                        data['dt'],
                        data['sys']['sunrise'],
                        data['sys']['sunset'],
                        data['timezone']
                    )
    )
        print("Weather data inserted successfully!")
    except (psycopg2.DatabaseError, Exception) as error:
        print(error)


print(DASHLINE)
print(f"Starting Process. Retrieving Weather Data for {args.location}.")
print(DASHLINE)
print("Setting geolocator nominatim...")
geolocator = Nominatim(user_agent="weather_data", timeout=10)  # Add timeout
print("...Now retrieving location coordinates.")
try:
    location = geolocator.geocode(args.location)
    if not location:
        print(f"Could not find location: {args.location}")
        exit(1)
except Exception as e:
    print(f"Error getting location: {e}")
    exit(1)

print("Coordinates available. Sending to API...")
print(DASHLINE)
data = get_weather(location=location)
if data:
    print("Now populating Table")
    if args.create_table:
        create_table()

    populate_table(data=data)
    print("Exiting Process")
else:
    print("Failed to retrieve weather data. Please check error logs or change location.")
