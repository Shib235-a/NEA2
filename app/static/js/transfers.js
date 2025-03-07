document.addEventListener("DOMContentLoaded",  () => {

    const pathParts = window.location.pathname.split("/"); // ["", "teammanagement", "1"]
    const saveId = pathParts[2]; // Extracts "1"

    const returnbtn = document.getElementById("return-btn");
    if (returnbtn) {
        returnbtn.addEventListener("click", () => {
            window.location.href = `/game/${saveId}`;
        });
    }

    async function makeTransfer(playerId) {
        const response = await fetch(`/transferpage/maketransfer/${saveId}/${playerId}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
        });
        const data = await response.json();
        if (data.error) {
            alert(data.error);
        } else {
            location.reload();
        }
    }


    window.makeTransfer = makeTransfer;
});