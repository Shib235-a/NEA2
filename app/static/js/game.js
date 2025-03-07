document.addEventListener("DOMContentLoaded", () => {
    const pathParts = window.location.pathname.split("/");
    const saveId = pathParts.length > 2 ? pathParts[2] : null; // Safer extraction
    console.log("Extracted saveId:", saveId);

    const teamManagementBtn = document.getElementById("team-management-btn");
    const simulateBtn = document.getElementById("simulate-btn");
    const homeBtn = document.getElementById("home-btn");
    const leaguetableBtn = document.getElementById("view-table-btn");
    const playerstatsBtn = document.getElementById("view-stats-btn");
    const transfersBtn = document.getElementById("transfers-btn");

    console.log("Simulate Button:", simulateBtn);


    if (simulateBtn && saveId) {
        simulateBtn.addEventListener("click", () => {
            window.location.href = `/simulate/${saveId}`;
        });
    } else {
        console.error("Simulate button or saveId is missing!");
    }

    if (teamManagementBtn && saveId) {
        console.log("Team manage button exist");
        teamManagementBtn.addEventListener("click", () => {
            window.location.href = `/teammanagement/${saveId}`;
        });
    }

    if (homeBtn) {
        console.log("Home button exist");
        homeBtn.addEventListener("click", async () => {
            await fetch("/teammanagement/startingxi/reset", { method: "POST" });
            window.location.href = "/";
        });
    }

    leaguetableBtn.addEventListener("click", () => {
        window.location.href = `/viewtable/${saveId}`;
    });

    playerstatsBtn.addEventListener("click", () => {
        window.location.href = `/viewplayerstats/${saveId}`;
    });

    transfersBtn.addEventListener("click", () => {
        window.location.href = `/transferpage/${saveId}`;
    });
    
});