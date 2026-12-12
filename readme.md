# Beanstalk

This server is not yet production ready! Even though it can run, it is not fully prepared for a production environment. Check the repository every few days for updates. 

Server requires Python 3.11+

Beanstalk is a virtual currency trading server that you can host yourself or use the official instance at [beanstalk.bkd.lol](https://beanstalk.bkd.lol/).

# Set up an instance

Clone the repository:

`git clone https://github.com/bakedb/beanstalk.git && cd beanstalk`

Run the setup script:

`./setup.sh`

Create an admin account:

`flask create-admin [admin username]`

Run the application:

`./run.sh [port]`

The port will be set to 8000 if one is not specified.

Docker implementation coming eventually!