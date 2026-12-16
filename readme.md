# Beanstalk

This server is not yet production ready! Even though it can run, it is not fully prepared for a production environment. Check the repository every few days for updates. 

Server requires Python 3.11+

Beanstalk is a virtual currency trading server that you can host yourself or use the official instance at [beanstalk.bkd.lol](https://beanstalk.bkd.lol/).

# Set up an instance with Docker (recommended)

1. Clone the repository:

```bash
git clone https://github.com/bakedb/beanstalk.git && cd beanstalk
```

2. Edit the config file (`branding.toml`).

3. Copy the `secrets.env` file:

```bash
cp secrets.env.example secrets.env
```

There should be no need to edit it.

4. Build the container:

```bash
docker compose up -d --build
```

5. Create an admin account:

```bash
docker compose exec web flask create-admin username
```

# Set up an instance without Docker

1. Clone the repository:

```bash
git clone https://github.com/bakedb/beanstalk.git && cd beanstalk
```

2. Edit the config file (`branding.toml`).

3. Copy the `secrets.env` file:

```bash
cp secrets.env.example secrets.env
```

There should be no need to edit it.

4. Run the setup script:

```bash
./setup.sh
```

5. Create an admin account:

```bash
flask create-admin username
```

6. Run the application:

```bash
./run.sh [port]
```

The port will be set to 8000 if one is not specified.
