window.onload = function () {
    console.log("js is up and running");
    
    fetch("/pastUploads")
    .then(function (response) {
        return response.json();
    })
    .then(function (jsonData) {
        console.log(jsonData);
        displayResponse(jsonData["test-response"],jsonData['presigned'])
    });
}

function displayResponse(theResult, signedUrls){
    // document.querySelector("#results").innerHTML = "";
     let back = document.createElement("div");
    back.id = "back";
     document.querySelector("#results").appendChild(back);
    for (let i = 0; i < theResult.length; i++) { 
        let container = document.createElement("div");
        container.classList.add("outer");
        back.appendChild(container);

        let img = document.createElement("img");
        img.setAttribute("src", signedUrls[i]);
        container.appendChild(img);
    }
}