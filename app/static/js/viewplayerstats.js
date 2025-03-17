document.addEventListener("DOMContentLoaded", async () => {
    const pathParts = window.location.pathname.split("/");
    const saveId = pathParts.length > 2 ? pathParts[2] : null;

    const returnBtn = document.getElementById("return-btn");
    if (returnBtn) {
        returnBtn.addEventListener("click", () => {
            window.location.href = `/game/${saveId}`;
        });
    }

    try {
        let response = await fetch(`/getplayerstats/${saveId}`, { method: "GET" });
        let playerStats = await response.json();

        let playerGoals = playerStats.player_goals;
        let playerAssists = playerStats.player_assists;

        if (!Array.isArray(playerGoals) || !Array.isArray(playerAssists)) {
            console.error("Error: Player stats data is not in array format.", playerStats);
            return;
        }

        // Sort player stats
        playerGoals.sort((a, b) => b.goals - a.goals);
        playerAssists.sort((a, b) => b.assists - a.assists);

        // Create Goals Table
        const goalsTable = createTable("Top Scorers", ["Player", "Goals"], playerGoals.slice(0, 10), "goals");

        // Create Assists Table
        const assistsTable = createTable("Top Assist Providers", ["Player", "Assists"], playerAssists.slice(0, 10), "assists");

        // Append tables to containers
        document.getElementById("goals-container").appendChild(goalsTable);
        document.getElementById("assists-container").appendChild(assistsTable);

    } catch (error) {
        console.error("Error loading player stats:", error);
    }
});

// Function to create a styled table
function createTable(title, headers, data, statType) {
    const tableWrapper = document.createElement("div");
    tableWrapper.className = "table-wrapper";

    const tableTitle = document.createElement("h2");
    tableTitle.textContent = title;
    tableWrapper.appendChild(tableTitle);

    const table = document.createElement("table");

    // Create header row
    const headerRow = document.createElement("tr");
    headers.forEach(headerText => {
        const header = document.createElement("th");
        header.textContent = headerText;
        headerRow.appendChild(header);
    });
    table.appendChild(headerRow);

    // Create data rows
    data.forEach(async (player) => {
        let response = await fetch(`/api/routers/players/${player.player}`, { method: "GET" });
        let result = await response.json();
        let playerName = result.name || "Unknown";

        const row = document.createElement("tr");
        const cells = [playerName, player[statType]];
        cells.forEach(cellText => {
            const cell = document.createElement("td");
            cell.textContent = cellText;
            row.appendChild(cell);
        });
        table.appendChild(row);
    });

    tableWrapper.appendChild(table);
    return tableWrapper;
}
