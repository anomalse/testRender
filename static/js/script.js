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
    
    // for (let i = 0; i < theResult.length; i++) { 
        let container = document.createElement("div");
        container.classList.add("outer");
        back.appendChild(container);
        
        let img = document.createElement("img");
        img.setAttribute("src", signedUrls[theResult.length-1]); // only the last one
        container.appendChild(img);        
    // }

    printResult(img)
}

function printResult(img){
    img.addEventListener("load", () => { window.print()})
}

// async function getIterations() {
//     try {
//         await fetch("/pastUploads")
//            .then(function (response) {
//             return response.json();
//           })
//            .then(function (jsonData) {
//            console.log(jsonData);
//            displayResponse(jsonData["test-response"],jsonData['presigned'])
//           });
//     } catch (err) {
//         console.log(err)
//     }
// }


// function placeConcreteIterations(filename, i) {
//     const url = `/static/uploads/${filename}`;
//     // display previous files on timeline
//     const img = document.createElement("img")
//     img.src = url;
//     document.body.appendChild(img)
//     console.log("here")
    
// };

// function placeNewConcreteIteration(filename) {
//     const url = `/static/uploads/${filename}`; // change this for location of most recent, or name of most recent
//     // display most recent file on homepage
//     const recent = document.createElement("recent")
//     recent.src = url;
//     document.body.appendChild(recent)
//     console.log("here")
//     console.log(filename)
// };


// send an event to flask; flask adds one to this visitor's session counter
async function log(event) {
    await fetch("/log", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ event: event }),
        keepalive: true
    });
}

// count clicks
addEventListener("click", () => log("clicks"));

// count tab leaves
addEventListener("visibilitychange", () => {
    if (document.hidden) log("tab_leaves");
});

// Refresh the visitor's location and network details on every page load.
(async () => {
    const d = await (await fetch("https://ipwho.is/")).json();
    await fetch("/location", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            city: d.city,
            region: d.region,
            org: d.connection?.org
        })
    });
})();

// (async () => {
//   const res = await fetch('https://ipwho.is/');
//   const data = await res.json();
//   if (!data.success) {
//     console.error(data.message);
//     return;
//   }
//   console.log(`${data.country} ${data.flag.emoji}`); // Example: United States 🇺🇸
// })();