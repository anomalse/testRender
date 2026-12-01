from flask import Flask, render_template, request
from flask_socketio import SocketIO, send, emit, join_room, leave_room
import os
app = Flask(__name__)
#needed for sockets
app.config['SECRET_KEY'] = 'your_secret_key'
#command in render
#gunicorn --worker-class gevent app:app
# Allow CORS for Render's proxy and external clients for RENDER
socketio = SocketIO(app, cors_allowed_origins="*")


# socketio = SocketIO(app)

@app.route('/')
def index():
     #return render_template('socketTest.html')
     #return render_template('socketP5Test.html')
     return render_template('socket_p5_Connect.html')


users = {} #for maintaining the users
#handle new connection
@socketio.on('connect')
def connectFunction ():
     app.logger.info(request.sid)
# Handle new user joining     
@socketio.on('join')
def handle_join(username):
    users[request.sid] = username  # Store username by session ID
    app.logger.info("in join function")
    app.logger.info(users[request.sid])
    app.logger.info(request.sid)
    # send back message
    emit("join-complete", f"{username} joined the chat")

@socketio.on('textData')
def handle_text(data):
     app.logger.info(request.sid)
     app.logger.info(data)
     dataToSend ={}
      #send to everyone but me
     dataToSend["user"] = users[request.sid]
     dataToSend["data"] = data["data"]
     emit("dataFromServer",dataToSend,broadcast =True,skip_sid=request.sid)

@socketio.on('newFlower')
def handle_flower(flower):
    app.logger.info(request.sid)
    app.logger.info(flower)
    emit("flowerFromServer",flower,broadcast =True,skip_sid=request.sid)


@socketio.on('disconnect')
def handle_disconnect():
  app.logger.info(request.sid)
  app.logger.info("has disconnected")
  #remove from dictionary
  users.pop(request.sid)
  
#app.run(debug = True)
#socketio.run(app, debug=True)

if __name__ == "__main__":
    #app.run()
    port = int(os.environ.get("PORT", 10000))
    socketio.run(app,host="0.0.0.0", port="port")
