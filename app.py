from dotenv import load_dotenv
import os
import boto3
from botocore.client import Config
from flask import Flask,render_template,request,redirect, url_for,session
# use flask_pymongo instead of  normal pymongo (simplifies integration)
from flask_pymongo import PyMongo
from datetime import datetime 
format_string = "%Y-%m-%d"
load_dotenv()  # Load variables from .env and .flaskenv
db_user = os.getenv('MONGODB_USERNAME')
db_pass = os.getenv('MONGODB_PASSWORD')
print(db_user)
uri = os.getenv("MONGODB_URI")

print(os.getenv('R2_ACCOUNT_ID'))

# for r2 cloud hosting 
# Initialize R2 S3-compatible client
s3 = boto3.client(
    service_name="s3",
    endpoint_url=f"https://{os.getenv('R2_ACCOUNT_ID')}.r2.cloudflarestorage.com",
    aws_access_key_id=os.getenv("R2_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("R2_SECRET_ACCESS_KEY"),
    region_name="auto",  # R2 requires 'auto'
    config=Config(signature_version="s3v4")
)

BUCKET_NAME = os.getenv("R2_BUCKET_NAME")

db_name = os.getenv('DATABASE_NAME')
uri = uri+f"/{db_name}?retryWrites=true&w=majority"
app = Flask(__name__)
# set a config var
app.config["MONGO_URI"] = uri
app.secret_key = 'BAD_SECRET_KEY'
# UPLOAD_FOLDER = 'static/uploads' 
# app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 # 16 MB limit


mongo = PyMongo(app)
try:
    #get details of the client
    print (mongo.cx)
    print("You successfully connected to MongoDB!")
except Exception as e:
    print(e)

@app.route('/')
def index():
    return render_template("index.html")


@app.route('/insertTestPage')
def insertTest():
    session.pop('ids', default=None)
    return render_template("testInsert.html")

# a route
@app.route('/insertMany')
def insertMany():
    data = [
{'owner_name': 'Sarah',
'plant_name' : 'Snake Plant',
'birthDate':datetime.strptime("2002-06-12", format_string),
'geoLoc': 'Montreal',
'descript': 'Description for the plant',
'imagePath': 'images/one.png'
},
{
'owner_name': 'Sarah',
'plant_name' :'Cactus',
'birthDate' :datetime.strptime("2005-06-13", format_string),
'geoLoc':'Toronto',
'descript':'Description for the plant',
'imagePath': 'images/seven.png'
},
 
 {
'owner_name': 'Sarah',
'plant_name' : 'Agapanthus',
'birthDate': datetime.strptime("2003-03-19", format_string),
'geoLoc': 'Halifax',
'descript': 'Description for the plant',
'imagePath': 'images/seventeen.png'
},
 {
'owner_name': 'Stephen',
'plant_name' : 'Baby Rubber Plant',
'birthDate ': datetime.strptime("1997-07-18", format_string),
'geoLoc': 'Edinborough',
'descript':'Description for the plant',
'imagePath': 'images/ten.png'
},
 
{
'owner_name': 'Stephen',
'plant_name' : 'Dahlia',
'birthDate' :datetime.strptime("2000-05-06", format_string),
'geoLoc':'London',
'descript':'Description for the plant',
'imagePath': 'images/thirteen.png'
},
 
{
'owner_name' : 'Harold',
'plant_name' : 'Daphne',
'birthDate': datetime.strptime("2012-10-21", format_string),
'geoLoc':'New York',
'descript':'Description for the plant',
'imagePath': 'images/three.png'
},
{
'owner_name' : 'Martha',
'plant_name' : 'Daylily',
'birthDate' :datetime.strptime("2017-08-21", format_string),
'geoLoc':'Paris',
'descript':'Description for the plant',
'imagePath': 'images/nine.png'
}
]

    try:
        # insert many works :)
        result = mongo.db.plantRepo.insert_many(data)
        session['ids'] = result.inserted_ids
        return redirect(url_for('testIds'))
    except Exception as e:
        print(e)

@app.route('/testIds')
def testIds():
    print(session['ids'])
    return render_template("testIds.html")


# a route
@app.route('/viewResults')
def viewResults():
    # result = mongo.db.plantRepo.find_one({})
    #result = mongo.db.plantRepo.find_one({})
    #find all
    #result = mongo.db.plantRepo.find()
    #result = mongo.db.plantRepo.find({'points':{'$gt':5}})
    startTime = datetime.strptime("2003-01-12", format_string)
    #result= mongo.db.plantRepo.find({'birthDate':{'$gt':startTime}})
    endTime = datetime.strptime("2015-01-12", format_string)
    #result = mongo.db.plantRepo.find(
        #{'$and':[{'birthDate':{'$gt':startTime}},{'birthDate':{'$lt':endTime}} ]})
    # result = mongo.db.plantRepo.find(
    #     {'$or':[{'owner_name':'Sarah'},{'owner_name':'Martha'} ]})

    # result = mongo.db.plantRepo.find(
    #     {'$or':[{'owner_name':'Sarah'},{'owner_name':'Martha'}]}).sort("birthDate",-1)

    # result = mongo.db.plantRepo.find(
    #     {'$or':[{'owner_name':'Sarah'},{'owner_name':'Martha'}]}).sort("birthDate",1).limit(2)

    options = {'_id':0,'owner_name':1,'plant_name':1,'imagePath':1}
    # result =  mongo.db.plantRepo.find({},options)

    #result = mongo.db.plantRepo.find(
     #{'$or':[{'owner_name':'Sarah'},{'owner_name':'Martha'}]},options).sort("birthDate",-1).limit(3)

    #resultCount = mongo.db.plantRepo.count_documents({})
    #resultCount = mongo.db.plantRepo.count_documents({'owner_name':'Sarah'})
    resultCount = mongo.db.plantRepo.count_documents({"$or":[{'owner_name':'Sarah'},{'owner_name':'Martha'}]})
    print(resultCount)
    result ={}
    return render_template("viewResults.html", result = result, resultCount=resultCount)

@app.route('/updateOne')

def updateOne():
     try:
        updatedRepoItem= mongo.db.plantRepo.find_one_and_update(
            {'plant_name' :'Agapanthus'},
            {'$set':{'descript':'a more precise description'}}
            )
        return redirect(url_for("insertTest"))
     except Exception as e:
        print(e)

@app.route('/updatePoints')
def updatePoints():
     try:
        updatedRepoItem= mongo.db.plantRepo.find_one_and_update(
            {'user' :'maria'},
            {'$inc':{'points':2}}
            )
        return redirect(url_for("insertTest"))
     except Exception as e:
        print(e)

@app.route('/updateOneRepeat')
def updateOneRepeat():
     try:
        updatedRepoItem= mongo.db.plantRepo.find_one_and_update(
            {'owner_name' :'Sarah'},
            {'$set':{'descript':'a more precise description for all sarahs','title':'test123'}}
            )
        return redirect(url_for("insertTest"))
     except Exception as e:
 
        print(e) 

@app.route('/updateMany')
def updateMany():
     try:
        updatedRepoItem= mongo.db.plantRepo.update_many(
            {'owner_name' :'Sarah'},
            {'$set':{'descript':'a more precise description for all sarahs','title':'testALL'}}
            )
        return redirect(url_for("insertTest"))
     except Exception as e:
        print(e)


@app.route('/insertDynamic')
def insertDynamic():
  return render_template("insertPlantMongo.html")

@app.route("/postPlantFormFetch",methods = ['POST'])
def postPlantFormFetch():
     #key is the same as in the form :)
    uploadedfile = request.files['the_file']
    #save file to uploads folder
    #filePath = os.path.join(app.config['UPLOAD_FOLDER'], uploadedfile.filename)
    #app.logger.info(filePath)
    # uploadedfile.save(filePath)
    # app.logger.info(uploadedfile.filename)

    # Upload stream directly to R2
    s3.upload_fileobj(
        uploadedfile,
        BUCKET_NAME,
        uploadedfile.filename,
        ExtraArgs={"ContentType": uploadedfile.content_type},
    )

    dataToMongo = {
    'owner_name': request.form['o_name'],
    'plant_name' : request.form['p_name'],
    'birthDate': datetime.strptime(request.form['a_date'], format_string),
    'geoLoc': request.form['plant-home'],
    'descript': request.form['a_descript'],
    'imagePath': uploadedfile.filename
    }
    try:
        res = mongo.db.plantRepo.insert_one(dataToMongo)
        #return the file name
        return({"testInsert":"success"})
    
    except Exception as e:
   
        print(e)

@app.route('/viewAndSearchMongo')
def viewAndSearchMongo():
    return render_template("viewAndSearchMongo.html")

@app.route('/passToFlask')
def passToFlask():
    print(request.args)
    signed_urls =[]
    searchField = request.args['a_search']
    try:
        results = mongo.db.plantRepo.find({"owner_name":"priscilla"})
          #return the file name
        #return ({"test-response": "success"})
        json_array = list(results)
        print(json_array)
        for el in json_array:
            #print(el)
            # Fetch the object
            #response = s3.get_object(Bucket=BUCKET_NAME, Key=results[0]['imagePath'])
            #print(response["Body"].read())
            #Generate a temporary URL valid for 1 hour (3600 seconds)
            presigned_url = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": BUCKET_NAME, "Key": el['imagePath']},
            ExpiresIn=3600,
            )
            signed_urls.append(presigned_url)
        #print( presigned_url )

       
        return ({"test-response":json_array,"presigned":signed_urls})
    except Exception as e:
        print(e)
        return ({"test-response": e})

#   #return the file name
#     return({"imagePath":filePath})

# app.run(debug = True)

# try:
#     #get details of the client
#     print (mongo.cx)
#     #get db
#     print (mongo.db)
#     #get collection
#     print (mongo.db.plantRepo)
#     print("You successfully connected to MongoDB!")
# except Exception as e:
#     print(e)
# result = mongo.db.plantRepo.insert_one({"testKeyMon":"testValueMon"})
# print(result)

# Your routes here...

if __name__ == "__main__":
    #app.run()
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port="port")