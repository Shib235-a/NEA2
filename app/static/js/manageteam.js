document.addEventListener("DOMContentLoaded", () => {

    const pathParts = window.location.pathname.split("/"); // ["", "teammanagement", "1"]
    const saveId = pathParts[2]; // Extracts "1"

    const returnbtn = document.getElementById("return-btn");
    if (returnbtn) {
        returnbtn.addEventListener("click", () => {
            window.location.href = `/game/${saveId}`;
        });
    }



    function addToXI(playerId) {
        fetch(`/teammanagement/addtostartingxi/${playerId}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert(data.error);
            } else {
                location.reload();
            }
        })
        .catch(error => console.error("Error:", error));
    }

    function removeFromXI(playerId) {
        fetch(`/teammanagement/removefromstartingxi/${playerId}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                alert(data.error);
            } else {
                location.reload();
            }
        })
        .catch(error => console.error("Error:", error));
    }

    window.addToXI = addToXI;
    window.removeFromXI = removeFromXI;



});