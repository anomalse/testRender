window.onload = function () {
  console.log("loaded");
  let uName = "";
  let io_client = io(); //js library
  let clientSocket = io_client.connect("http://localhost:5000");
  console.log(clientSocket);

  document.querySelector("#uButton").addEventListener("click", function () {
    uName = document.querySelector("#uName").value;
    console.log(uName);
    //inital handshake send to server
    clientSocket.emit("join", uName); // Notify server of new user
  });

  //receive notice from server :)
  clientSocket.on("join-complete", function (data) {
    console.log("server registered my join");
    //hide the username input
    document.querySelector(".username-container").style.display = "none";
    document.querySelector("#chat").style.display = "block";
  });

  document.querySelector("#sub").addEventListener("click", function (event) {
    event.preventDefault();
    let myMessage = document.querySelector("#message").value;
    console.log(myMessage);
    let dataToSend = { data: myMessage };
    clientSocket.emit("textData", dataToSend);
    let li_item = document.createElement("li");
    li_item.style = "list";
    li_item.innerHTML = `user: ${uName} ------ message: ${myMessage}`;
    document.querySelector("#chatList").appendChild(li_item);
    document.querySelector("#message").value = "";
  });

  clientSocket.on("dataFromServer", function (incomingData) {
    console.log(incomingData.data);
    let li_item = document.createElement("li");
    li_item.style = "list";
    li_item.innerHTML = `user: ${incomingData.user} ------ message: ${incomingData.data}`;
    document.querySelector("#chatList").appendChild(li_item);
  });
  
};
