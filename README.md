# Converteo Onboarding - Data Engineering

Welcome to this Data Engineering onboarding project! 👋

## 🌍 Global Architecture

The project consists of two main components communicating over a Docker network:

*   **Server**: A PostgreSQL database container that stores the weather data.
*   **Client**: A Python application container that fetches weather data from an API and inserts it into the PostgreSQL database.

Both containers communicate via a shared Docker network named `weather`.

## 🚀 Set up & Run

Follow these steps to get your pipeline up and running.

### 1. Configuration

First, create a `.env` file in the root directory (`converteo-onboarding-DE/`) with the following credentials.

> **Note:** `POSTGRES_HOST` must be set to `postgres-db`, as this will be the name of our database container on the network.

```ini
WEATHER_KEY=YOUR_API_KEY
POSTGRES_PASSWORD=YOUR_PASSWORD
POSTGRES_USER=YOUR_USER
POSTGRES_DB=YOUR_DATABASE
POSTGRES_HOST=postgres-db
```

### 2. Create the Network

Create the bridge network to allow our containers to talk to each other:

```bash
docker network create weather
```

### 3. Run the Database (Server)

Launch the PostgreSQL container. This command connects it to the `weather` network and sets up the default user and database using your environment variables (replace values if you are not using the `.env` file directly, or ensure your shell loads them).

```bash
docker run --name postgres-db --network=weather \
-e POSTGRES_PASSWORD=YOUR_PASSWORD \
-e POSTGRES_USER=YOUR_USER \
-e POSTGRES_DB=YOUR_DATABASE \
-p 5432:5432 \
-v $(pwd)/postgres-data:/var/lib/postgresql/data \
-d postgres:14.20
```

*   `-v`: This mounts a local volume so your data persists even if the container stops.

### 4. Build and Run the App (Client)

Now, let's build and run the data ingestion application.

**Build the image:**

Navigate to the client directory `Docker/client` and build the image:

```bash
cd Docker/client
docker build -t weather_api .
```

**Run the application:**

Go back to the root or run this command to start the data extraction process. We pass the location we want to check (e.g., "Paris, France").

```bash
docker run --network=weather --env-file ../../.env weather_api -create_table --location "Paris, France"
```

### ✅ Expected Output

If everything goes well, you should see logs indicating the process is working:

```
---------------------------------------------
Starting Process. Retrieving Weather Data for Paris, France.
---------------------------------------------
Setting geolocator nominatim...
...Now retrieving location coordinates.
Coordinates available. Sending to API...
---------------------------------------------
Successful, returning response as json.
Now populating Table
Table created successfully!
Weather data inserted successfully!
Exiting Process
```

Happy coding! 🎉
