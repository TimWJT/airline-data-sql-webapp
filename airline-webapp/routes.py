# Importing the Flask Framework

from flask import *
import database
import configparser
import pg8000
# from flask_caching import Cache

# appsetup

page = {}
session = {}

# Initialise the FLASK application
app = Flask(__name__)
app.secret_key = 'SoMeSeCrEtKeYhErE'


# Debug = true if you want debug output on error ; change to false if you dont
app.debug = True


# Read my unikey to show me a personalised app
config = configparser.ConfigParser()
config.read('config.ini')
dbuser = config['DATABASE']['user']
portchoice = config['FLASK']['port']
if portchoice == '10000':
    print('ERROR: Please change config.ini as in the comments or Lab instructions')
    exit(0)

session['isadmin'] = False

###########################################################################################
###########################################################################################
####                                 Database operative routes                         ####
###########################################################################################
###########################################################################################


#####################################################
##  Cache
#####################################################

# cache = Cache(app, config={'CACHE_TYPE': 'simple'})  # simple cache (in-memory)
# cache.init_app(app)

#####################################################
##  INDEX
#####################################################

# What happens when we go to our website (home page)
@app.route('/')
def index():
    # If the user is not logged in, then make them go to the login page
    if( 'logged_in' not in session or not session['logged_in']):
        return redirect(url_for('login'))
    page['username'] = dbuser
    page['title'] = 'Welcome'
    return render_template('welcome.html', session=session, page=page)

#####################################################
# User Login related                        
#####################################################
# login
@app.route('/login', methods=['POST', 'GET'])
def login():
    page = {'title' : 'Login', 'dbuser' : dbuser}
    # If it's a post method handle it nicely
    if(request.method == 'POST'):
        # Get our login value
        val = database.check_login(request.form['userid'], request.form['password'])
        print(val)
        print(request.form)
        # If our database connection gave back an error
        if(val == None):
            errortext = "Error with the database connection."
            errortext += "Please check your terminal and make sure you updated your INI files."
            flash(errortext)
            return redirect(url_for('login'))

        # If it's null, or nothing came up, flash a message saying error
        # And make them go back to the login screen
        if(val is None or len(val) < 1):
            flash('There was an error logging you in')
            return redirect(url_for('login'))

        # If it was successful login
        print(val[0])
        session['name'] = val[0]['firstname']
        session['userid'] = request.form['userid']
        session['logged_in'] = True
        session['isadmin'] = val[0]['isadmin']
        return redirect(url_for('index'))
    else:
        # Else, they're just looking at the page
        if('logged_in' in session and session['logged_in'] == True):
            return redirect(url_for('index'))
        return render_template('index.html', page=page)

# logout
@app.route('/logout')
def logout():
    session['logged_in'] = False
    flash('You have been logged out')
    return redirect(url_for('index'))



########################
#List All Items#
########################

@app.route('/users')
def list_users():
    '''
    List all rows in users by calling the relvant database calls and pushing to the appropriate template
    '''
    # connect to the database and call the relevant function
    users_listdict = database.list_users()

    # Handle the null condition
    if (users_listdict is None):
        # Create an empty list and show error message
        users_listdict = []
        flash('Error, there are no rows in users')
    page['title'] = 'List Contents of users'
    return render_template('list_users.html', page=page, session=session, users=users_listdict)
    

########################
#List Single Items#
########################


@app.route('/users/<userid>')
def list_single_users(userid):
    '''
    List all rows in users that match a particular id attribute userid by calling the 
    relevant database calls and pushing to the appropriate template
    '''

    # connect to the database and call the relevant function
    users_listdict = None
    users_listdict = database.list_users_equifilter("userid", userid)

    # Handle the null condition
    if (users_listdict is None or len(users_listdict) == 0):
        # Create an empty list and show error message
        users_listdict = []
        flash('Error, there are no rows in users that match the attribute "userid" for the value '+userid)
    page['title'] = 'List Single userid for users'
    return render_template('list_users.html', page=page, session=session, users=users_listdict)


########################
#List Search Items#
########################

@app.route('/consolidated/users')
def list_consolidated_users():
    '''
    List all rows in users join userroles 
    by calling the relvant database calls and pushing to the appropriate template
    '''
    # connect to the database and call the relevant function
    users_userroles_listdict = database.list_consolidated_users()

    # Handle the null condition
    if (users_userroles_listdict is None):
        # Create an empty list and show error message
        users_userroles_listdict = []
        flash('Error, there are no rows in users_userroles_listdict')
    page['title'] = 'List Contents of Users join Userroles'
    return render_template('list_consolidated_users.html', page=page, session=session, users=users_userroles_listdict)

@app.route('/user_stats')
def list_user_stats():
    '''
    List some user stats
    '''
    # connect to the database and call the relevant function
    user_stats = database.list_user_stats()

    # Handle the null condition
    if (user_stats is None):
        # Create an empty list and show error message
        user_stats = []
        flash('Error, there are no rows in user_stats')
    page['title'] = 'User Stats'
    return render_template('list_user_stats.html', page=page, session=session, users=user_stats)

@app.route('/users/search', methods=['POST', 'GET'])
def search_users_byname():
    '''
    List all rows in users that match a particular name
    by calling the relevant database calls and pushing to the appropriate template
    '''
    if(request.method == 'POST'):

        search = database.search_users_customfilter(request.form['searchfield'],"~",request.form['searchterm'])
        print(search)
        
        users_listdict = None

        if search == None:
            errortext = "Error with the database connection."
            errortext += "Please check your terminal and make sure you updated your INI files."
            flash(errortext)
            return redirect(url_for('index'))
        if search == None or len(search) < 1:
            flash(f"No items found for search: {request.form['searchfield']}, {request.form['searchterm']}")
            return redirect(url_for('index'))
        else:
            
            users_listdict = search
            # Handle the null condition'
            print(users_listdict)
            if (users_listdict is None or len(users_listdict) == 0):
                # Create an empty list and show error message
                users_listdict = []
                flash('Error, there are no rows in users that match the searchterm '+request.form['searchterm'])
            page['title'] = 'Users search by name'
            return render_template('list_users.html', page=page, session=session, users=users_listdict)
            

    else:
        return render_template('search_users.html', page=page, session=session)
        
@app.route('/users/delete/<userid>')
def delete_user(userid):
    '''
    Delete a user
    '''
    # connect to the database and call the relevant function
    resultval = database.delete_user(userid)
    
    page['title'] = f'List users after user {userid} has been deleted'
    return redirect(url_for('list_consolidated_users'))
    
@app.route('/users/update', methods=['POST','GET'])
def update_user():
    """
    Update details for a user
    """
    # # Check if the user is logged in, if not: back to login.
    if('logged_in' not in session or not session['logged_in']):
        return redirect(url_for('login'))
    
    # Need a check for isAdmin

    page['title'] = 'Update user details'

    userslist = None

    print("request form is:")
    newdict = {}
    print(request.form)

    validupdate = False
    # Check your incoming parameters
    if(request.method == 'POST'):

        # verify that at least one value is available:
        if ('userid' not in request.form):
            # should be an exit condition
            flash("Can not update without a userid")
            return redirect(url_for('list_users'))
        else:
            newdict['userid'] = request.form['userid']
            print("We have a value: ",newdict['userid'])

        if ('firstname' not in request.form):
            newdict['firstname'] = None
        else:
            validupdate = True
            newdict['firstname'] = request.form['firstname']
            print("We have a value: ",newdict['firstname'])

        if ('lastname' not in request.form):
            newdict['lastname'] = None
        else:
            validupdate = True
            newdict['lastname'] = request.form['lastname']
            print("We have a value: ",newdict['lastname'])

        if ('userroleid' not in request.form):
            newdict['userroleid'] = None
        else:
            validupdate = True
            newdict['userroleid'] = request.form['userroleid']
            print("We have a value: ",newdict['userroleid'])

        if ('password' not in request.form):
            newdict['password'] = None
        else:
            validupdate = True
            newdict['password'] = request.form['password']
            print("We have a value: ",newdict['password'])

        print('Update dict is:')
        print(newdict, validupdate)

        if validupdate:
            #forward to the database to manage update
            userslist = database.update_single_user(newdict['userid'],newdict['firstname'],newdict['lastname'],newdict['userroleid'],newdict['password'])
        else:
            # no updates
            flash("No updated values for user with userid")
            return redirect(url_for('list_users'))
        # Should redirect to your newly updated user
        return list_single_users(newdict['userid'])
    else:
        return redirect(url_for('list_consolidated_users'))

######
## Edit user
######
@app.route('/users/edit/<userid>', methods=['POST','GET'])
def edit_user(userid):
    """
    Edit a user
    """
    # # Check if the user is logged in, if not: back to login.
    if('logged_in' not in session or not session['logged_in']):
        return redirect(url_for('login'))
    
    # Need a check for isAdmin

    page['title'] = 'Edit user details'

    users_listdict = None
    users_listdict = database.list_users_equifilter("userid", userid)

    # Handle the null condition
    if (users_listdict is None or len(users_listdict) == 0):
        # Create an empty list and show error message
        users_listdict = []
        flash('Error, there are no rows in users that match the attribute "userid" for the value '+userid)

    userslist = None
    print("request form is:")
    newdict = {}
    print(request.form)
    user = users_listdict[0]
    validupdate = False

    # Check your incoming parameters
    if(request.method == 'POST'):

        # verify that at least one value is available:
        if ('userid' not in request.form):
            # should be an exit condition
            flash("Can not update without a userid")
            return redirect(url_for('list_users'))
        else:
            newdict['userid'] = request.form['userid']
            print("We have a value: ",newdict['userid'])

        if ('firstname' not in request.form):
            newdict['firstname'] = None
        else:
            validupdate = True
            newdict['firstname'] = request.form['firstname']
            print("We have a value: ",newdict['firstname'])

        if ('lastname' not in request.form):
            newdict['lastname'] = None
        else:
            validupdate = True
            newdict['lastname'] = request.form['lastname']
            print("We have a value: ",newdict['lastname'])

        if ('userroleid' not in request.form):
            newdict['userroleid'] = None
        else:
            validupdate = True
            newdict['userroleid'] = request.form['userroleid']
            print("We have a value: ",newdict['userroleid'])

        if ('password' not in request.form):
            newdict['password'] = None
        else:
            validupdate = True
            newdict['password'] = request.form['password']
            print("We have a value: ",newdict['password'])

        print('Update dict is:')
        print(newdict, validupdate)

        if validupdate:
            #forward to the database to manage update
            userslist = database.update_single_user(newdict['userid'],newdict['firstname'],newdict['lastname'],newdict['userroleid'],newdict['password'])
        else:
            # no updates
            flash("No updated values for user with userid")
            return redirect(url_for('list_users'))
        # Should redirect to your newly updated user
        return list_single_users(newdict['userid'])
    else:
        # assuming GET request, need to setup for this
        return render_template('edit_user.html',
                           session=session,
                           page=page,
                           userroles=database.list_userroles(),
                           user=user)


######
## add items
######

    
@app.route('/users/add', methods=['POST','GET'])
def add_user():
    """
    Add a new User
    """
    # # Check if the user is logged in, if not: back to login.
    if('logged_in' not in session or not session['logged_in']):
        return redirect(url_for('login'))
    
    # Need a check for isAdmin

    page['title'] = 'Add user details'

    userslist = None
    print("request form is:")
    newdict = {}
    print(request.form)

    # Check your incoming parameters
    if(request.method == 'POST'):

        # verify that all values are available:
        if ('userid' not in request.form):
            # should be an exit condition
            flash("Can not add user without a userid")
            return redirect(url_for('add_user'))
        else:
            newdict['userid'] = request.form['userid']
            print("We have a value: ",newdict['userid'])

        if ('firstname' not in request.form):
            newdict['firstname'] = 'Empty firstname'
        else:
            newdict['firstname'] = request.form['firstname']
            print("We have a value: ",newdict['firstname'])

        if ('lastname' not in request.form):
            newdict['lastname'] = 'Empty lastname'
        else:
            newdict['lastname'] = request.form['lastname']
            print("We have a value: ",newdict['lastname'])

        if ('userroleid' not in request.form):
            newdict['userroleid'] = 1 # default is traveler
        else:
            newdict['userroleid'] = request.form['userroleid']
            print("We have a value: ",newdict['userroleid'])

        if ('password' not in request.form):
            newdict['password'] = 'blank'
        else:
            newdict['password'] = request.form['password']
            print("We have a value: ",newdict['password'])

        print('Insert parametesrs are:')
        print(newdict)

        database.add_user_insert(newdict['userid'], newdict['firstname'],newdict['lastname'],newdict['userroleid'],newdict['password'])
        # Should redirect to your newly updated user
        print("did it go wrong here?")
        return redirect(url_for('list_consolidated_users'))
    else:
        # assuming GET request, need to setup for this
        return render_template('add_user.html',
                           session=session,
                           page=page,
                           userroles=database.list_userroles())


###########################################################################################
###########################################################################################
####                                 Beginning of my code                              ####
###########################################################################################
###########################################################################################


######
## add flight
######

@app.route('/flights/add', methods=['POST', 'GET'])
def add_flight():
    """
    Add a new Flight
    """
    # # Check if the user is logged in, if not: back to login.
    if 'logged_in' not in session or not session['logged_in']:
        return redirect(url_for('login'))
    
    # Need a check for isAdmin
    if not session.get('isadmin'):
        flash('You do not have the required permissions to add flights.')
        return redirect(url_for('list_flights'))

    page['title'] = 'Add Flight Details'

    flightslist = None
    print("request form is:")
    newdict = {}
    print(request.form)

    # Check your incoming parameters
    if request.method == 'POST':

        # verify that all values are available:
        if 'flightid' not in request.form:
            # should be an exit condition
            flash("Cannot add flight without a flight ID")
            return redirect(url_for('add_flight'))
        else:
            newdict['flightid'] = request.form['flightid']
            print("We have a value: ", newdict['flightid'])

        if 'flightnumber' not in request.form:
            newdict['flightnumber'] = 'Empty flight number'
        else:
            newdict['flightnumber'] = request.form['flightnumber']
            print("We have a value: ", newdict['flightnumber'])

        if 'departureairportid' not in request.form:
            flash("Cannot add flight without a departure airport ID")
            return redirect(url_for('add_flight'))
        else:
            newdict['departureairportid'] = request.form['departureairportid']
            print("We have a value: ", newdict['departureairportid'])

        if 'arrivalairportid' not in request.form:
            flash("Cannot add flight without an arrival airport ID")
            return redirect(url_for('add_flight'))
        else:
            newdict['arrivalairportid'] = request.form['arrivalairportid']
            print("We have a value: ", newdict['arrivalairportid'])

        if 'departuretime' not in request.form:
            flash("Cannot add flight without a departure time")
            return redirect(url_for('add_flight'))
        else:
            newdict['departuretime'] = request.form['departuretime']
            print("We have a value: ", newdict['departuretime'])

        if 'arrivaltime' not in request.form:
            flash("Cannot add flight without an arrival time")
            return redirect(url_for('add_flight'))
        else:
            newdict['arrivaltime'] = request.form['arrivaltime']
            print("We have a value: ", newdict['arrivaltime'])

        if 'aircraftid' not in request.form:
            flash("Cannot add flight without an aircraft ID")
            return redirect(url_for('add_flight'))
        else:
            newdict['aircraftid'] = request.form['aircraftid']
            print("We have a value: ", newdict['aircraftid'])

        print('Insert parameters are:')
        print(newdict)

        try:
            database.add_flight_insert(newdict['flightid'], newdict['flightnumber'], newdict['departureairportid'], 
            newdict['arrivalairportid'], newdict['departuretime'], newdict['arrivaltime'], newdict['aircraftid'])

            print("Did it go wrong here?")
            return redirect(url_for('list_flights'))
    
        except pg8000.dbapi.IntegrityError:
            flash(f"An error occurred while adding the flight. Make sure the flightID does not already exist in database.")
            return redirect(url_for('add_flight'))

            
    else:
        return render_template('add_flight.html',
                               session=session,
                               page=page)



########################
#List All Flights
########################
# @cache.cached(timeout=300, key_prefix='flights_data') 

@app.route('/flights')
def list_flights():

    # connect to the database and call the relevant function
    flights_listdict = database.list_flights()

    # Handle the null condition
    if (flights_listdict is None):
        # Create an empty list and show error message
        flights_listdict = []
        flash('Error, there are no rows in flights')
    page['title'] = 'List Contents of Flights'
    return render_template('list_flights.html', page=page, session=session, flights=flights_listdict)


########################
#List Single Flight#
########################

@app.route('/flights/<flightid>')
def list_single_flight(flightid):


    # connect to the database and call the relevant function
    flights_listdict = None
    flights_listdict = database.list_flights_equifilter("flightid", flightid)

    # Handle the null condition
    if (flights_listdict is None or len(flights_listdict) == 0):
        # Create an empty list and show error message
        flights_listdict = []
        flash('Error, there are no rows in flights that match the attribute "flightid" for the value '+flightid)
    page['title'] = 'List Single Flight by ID'
    return render_template('list_flights.html', page=page, session=session, flights=flights_listdict)


########################
#List Consolidated Flights
########################

@app.route('/consolidated/flights')
def list_consolidated_flights():

    # connect to the database and call the relevant function
    flights_consolidated_listdict = database.list_consolidated_flights()

    # Handle the null condition
    if (flights_consolidated_listdict is None):
        # Create an empty list and show error message
        flights_consolidated_listdict = []
        flash('Error, there are no rows in consolidated flights')
    page['title'] = 'List Contents of Consolidated Flights'
    return render_template('list_consolidated_flights.html', page=page, session=session, flights=flights_consolidated_listdict)


########################
#Search Flights
########################

@app.route('/flights/search', methods=['POST', 'GET'])
def search_flights():

    if(request.method == 'POST'):

        search = database.search_flights_customfilter(request.form['searchfield'], "~", request.form['searchterm'])
        print(search)

        flights_listdict = None

        if search == None:
            errortext = "Error with the database connection."
            errortext += "Please check your terminal and make sure you updated your INI files."
            flash(errortext)
            return redirect(url_for('index'))

        if search == None or len(search) < 1:
            flash(f"No flights found for search: {request.form['searchfield']}, {request.form['searchterm']}")
            return redirect(url_for('index'))
        else:
            flights_listdict = search
            # Handle the null condition
            if (flights_listdict is None or len(flights_listdict) == 0):
                # Create an empty list and show error message
                flights_listdict = []
                flash('Error, there are no flights that match the search term '+request.form['searchterm'])
            page['title'] = 'Flights Search Results'
            return render_template('list_flights.html', page=page, session=session, flights=flights_listdict)

    else:
        return render_template('search_flights.html', page=page, session=session)


########################
#Delete Flight
########################

@app.route('/flights/delete/<flightid>')
def delete_flight(flightid):
    '''
    Delete a flight
    '''
    # connect to the database and call the relevant function
    resultval = database.delete_flight(flightid)

    page['title'] = f'List flights after flight {flightid} has been deleted'
    return redirect(url_for('list_flights'))

########################
#Update Flight#
########################

@app.route('/flights/update', methods=['POST', 'GET'])
def update_flight():

    if('logged_in' not in session or not session['logged_in']):
        return redirect(url_for('login'))

    page['title'] = 'Update Flight Details'

    flightslist = None

    print("request form is:")
    newdict = {}
    print(request.form)

    validupdate = False

    # Check incoming parameters
    if(request.method == 'POST'):

        if ('flightid' not in request.form):
            flash("Cannot update without a flight ID")
            return redirect(url_for('list_flights'))
        else:
            newdict['flightid'] = request.form['flightid']
            print("Flight ID: ", newdict['flightid'])

        # Correct field mapping: replacing 'origin' and 'destination' with the correct fields
        if ('flightnumber' not in request.form):
            newdict['flightnumber'] = None
        else:
            validupdate = True
            newdict['flightnumber'] = request.form['flightnumber']
            print("Flight Number: ", newdict['flightnumber'])

        if ('departureairportid' not in request.form):
            newdict['departureairportid'] = None
        else:
            validupdate = True
            newdict['departureairportid'] = request.form['departureairportid']
            print("Departure Airport ID: ", newdict['departureairportid'])

        if ('arrivalairportid' not in request.form):
            newdict['arrivalairportid'] = None
        else:
            validupdate = True
            newdict['arrivalairportid'] = request.form['arrivalairportid']
            print("Arrival Airport ID: ", newdict['arrivalairportid'])

        if ('departuretime' not in request.form):
            newdict['departuretime'] = None
        else:
            validupdate = True
            newdict['departuretime'] = request.form['departuretime']
            print("Departure Time: ", newdict['departuretime'])

        if ('arrivaltime' not in request.form):
            newdict['arrivaltime'] = None
        else:
            validupdate = True
            newdict['arrivaltime'] = request.form['arrivaltime']
            print("Arrival Time: ", newdict['arrivaltime'])

        if ('aircraftid' not in request.form):
            newdict['aircraftid'] = None
        else:
            validupdate = True
            newdict['aircraftid'] = request.form['aircraftid']
            print("Aircraft ID: ", newdict['aircraftid'])

        print('Update dict is:')
        print(newdict, validupdate)

        if validupdate:
            # Forward to the database to manage the update
            flightslist = database.update_single_flight(
                newdict['flightid'],
                newdict['flightnumber'],
                newdict['departureairportid'],
                newdict['arrivalairportid'],
                newdict['departuretime'],
                newdict['arrivaltime'],
                newdict['aircraftid']
            )
        else:
            flash("No updated values for flight with flight ID")
            return redirect(url_for('list_flights'))

        return list_single_flight(newdict['flightid'])
    else:
        return redirect(url_for('list_flights'))

 ######
## Edit flight
######
@app.route('/flights/edit/<int:flightid>', methods=['POST', 'GET'])
def edit_flight(flightid):
    """
    Edit a flight
    """
    # # Check if the user is logged in, if not: back to login.
    if 'logged_in' not in session or not session['logged_in']:
        return redirect(url_for('login'))

    # Need a check for isAdmin

    page['title'] = 'Edit flight details'

    flights_listdict = None
    flights_listdict = database.list_flights_equifilter("flightid", flightid)

    # Handle the null condition
    if flights_listdict is None or len(flights_listdict) == 0:
        # Create an empty list and show error message
        flights_listdict = []
        flash(f'Error, no flight found with flightid {flightid}')
        return redirect(url_for('list_flights'))

    flight = flights_listdict[0]
    newdict = {}
    validupdate = False

    # Check your incoming parameters
    if request.method == 'POST':
        # Verify that at least one value is available:
        if 'flightid' not in request.form:
            flash("Cannot update without a flightid")
            return redirect(url_for('list_flights'))
        else:
            newdict['flightid'] = request.form['flightid']

        # Map form fields to database fields (using correct field names)
        if 'flightnumber' in request.form and request.form['flightnumber']:
            validupdate = True
            newdict['flightnumber'] = request.form['flightnumber']

        if 'departureairportid' in request.form and request.form['departureairportid']:
            validupdate = True
            newdict['departureairportid'] = request.form['departureairportid']

        if 'arrivalairportid' in request.form and request.form['arrivalairportid']:
            validupdate = True
            newdict['arrivalairportid'] = request.form['arrivalairportid']

        if 'departuretime' in request.form and request.form['departuretime']:
            validupdate = True
            newdict['departuretime'] = request.form['departuretime']

        if 'arrivaltime' in request.form and request.form['arrivaltime']:
            validupdate = True
            newdict['arrivaltime'] = request.form['arrivaltime']

        if 'aircraftid' in request.form and request.form['aircraftid']:
            validupdate = True
            newdict['aircraftid'] = request.form['aircraftid']

        print('Update dict is:')
        print(newdict, validupdate)

        if validupdate:
            # Forward to the database to manage update
            database.update_single_flight(newdict['flightid'], newdict['flightnumber'], newdict['departureairportid'], newdict['arrivalairportid'], 
                newdict['departuretime'], 
                newdict['arrivaltime'], 
                newdict['aircraftid']
            )
            return redirect(url_for('list_single_flight', flightid=newdict['flightid']))
        else:
            # No updates
            flash("No updated values for flight with flightid")
            return redirect(url_for('list_flights'))
    else:
        # Assuming GET request, need to setup for this
        return render_template('edit_flight.html',
                               session=session,
                               page=page,
                               flight=flight)

@app.route('/airport_flight_stats')
def list_airport_flight_stats():

    # Connect to the database and call the relevant function
    airport_stats = database.list_airport_flight_stats()

    # Handle the null condition
    if (airport_stats is None):
        # Create an empty list and show an error message
        airport_stats = []
        flash('Error, there are no rows in airport_flight_stats')
    
    page['title'] = 'Airport Flight Stats'
    return render_template('list_airport_flight_stats.html', page=page, session=session, airports=airport_stats)
