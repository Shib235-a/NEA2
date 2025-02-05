document.addEventListener("DOMContentLoaded", () => {
    const pathParts = window.location.pathname.split("/");
    const saveId = pathParts.length > 2 ? pathParts[2] : null; // Safer extraction
    console.log("Extracted saveId:", saveId);

    const teamManagementBtn = document.getElementById("team-management-btn");
    const simulateBtn = document.getElementById("simulate-btn");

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

    
});