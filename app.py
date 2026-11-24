from flask import Flask,render_template,request
import json
import os
app = Flask(__name__)
# a route
@app.route('/')
def index():
    return render_template("p5_BreakOut.html")


# for the get from p5
@app.route('/getDataFromP5')
def getDataFromP5():
    #give back request.args
    app.logger.info(request.args["id"])
    app.logger.info(request.args["score"])



    # Check if the file exists (can be a file or directory)
    filePath="filesForP5/p5Data.json"
    # if os.path.exists(filePath):
    #     app.logger.info("file exists")
    #     jsonFile = open(filePath, "r+")
    #     theList = json.load(jsonFile)

    # Check if the file exists (can be a file or directory)
    filePath="filesForP5/p5Data.json"
    if os.path.exists(filePath):
        jsonFile = open(filePath, "r")
        theList = json.load(jsonFile)
        nameExists = False
        oldData = ""
        for el in theList:
            if el["id"].upper() ==  request.args["id"].upper():
                nameExists = True
                oldData = el["score"]
                el["score"] = request.args["score"]
                break # This exits the loop entirely
        #clear 
        # jsonFile.truncate(0)
        jsonFile.close()
        jsonFile_write = open(filePath, "w")
        if nameExists ==True: 
            json.dump(theList,  jsonFile_write, indent =4)
            jsonFile_write.close()
            return({"inFile":"true","score":oldData})
        else:
            theList.append(request.args)
            json.dump(theList, jsonFile_write, indent =4)
            jsonFile_write.close()
            return({"inFile":"false"})
#file not exists
    else:
        app.logger.info("file not exists")
        #open file for writing
        jsonFile = open(filePath, "w")
        list_m = [request.args]
        json.dump(list_m, jsonFile, indent =4)
        jsonFile.close()

    


    return({"inFile":"false"}) 

# Your routes here...

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)