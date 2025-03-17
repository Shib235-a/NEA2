document.addEventListener("DOMContentLoaded", async () => {
    const pathParts = window.location.pathname.split("/");
    const saveId = pathParts.length > 2 ? pathParts[2] : null;

    const returnbtn = document.getElementById("return-btn");
    if (returnbtn) {
        returnbtn.addEventListener("click", () => {
            window.location.href = `/game/${saveId}`;
        });
    }

    try {
        let response = await fetch(`/gettable/${saveId}`, { method: "GET" });
        let tableData = await response.json();
        let leagueTable = tableData.league_table;

        if (!Array.isArray(leagueTable)) {
            console.error("Error: League table data is not in array format.", tableData);
            return;
        }

        // Sort teams based on Points, then Goal Difference, then Goals For
        leagueTable.sort((a, b) => {
            if (b.Points !== a.Points) return b.Points - a.Points;
            if (b.GoalDifference !== a.GoalDifference) return b.GoalDifference - a.GoalDifference;
            return b.GoalsFor - a.GoalsFor; // If still tied, sort by Goals For
        });

        // Create Table Element
        const tableElement = document.createElement("table");

        // Table Header
        const headerRow = document.createElement("tr");
        const headers = ["#", "Team", "P", "W", "D", "L", "GF", "GA", "GD", "Pts"];
        headers.forEach(headerText => {
            const header = document.createElement("th");
            header.textContent = headerText;
            headerRow.appendChild(header);
        });
        tableElement.appendChild(headerRow);

        // Create rows for each team
        for (let index = 0; index < leagueTable.length; index++) {
            let team = leagueTable[index];
            let row = document.createElement("tr");

            // Set Background Color Based on Position
            if (index === 0) {
                row.style.backgroundColor = "#4CAF50"; // Champion (Green)
                row.style.color = "white";
            } else if (index >= 1 && index <= 3) {
                row.style.backgroundColor = "#3498db"; // Champions League (Blue)
                row.style.color = "white";
            } else if (index >= 4 && index <= 5) {
                row.style.backgroundColor = "#f39c12"; // Europa League (Orange)
                row.style.color = "white";
            } else if (index >= 17) {
                row.style.backgroundColor = "#e74c3c"; // Relegation (Red)
                row.style.color = "white";
            }

            // Fetch Team Name
            let response2 = await fetch(`/api/routers/teams/${team.Team}`, { method: "GET" });
            let teamData = await response2.json();
            let teamName = teamData.name || "Unknown";

            // Create Table Cells
            const cells = [
                index + 1, // Position #
                teamName,
                team.Played,
                team.Wins,
                team.Draws,
                team.Losses,
                team.GoalsFor,
                team.GoalsAgainst,
                team.GoalDifference,
                team.Points
            ];

            cells.forEach(cellText => {
                const cell = document.createElement("td");
                cell.textContent = cellText;
                row.appendChild(cell);
            });

            tableElement.appendChild(row);
        }

        // Append table to the container
        const container = document.getElementById("table-container");
        container.innerHTML = ""; // Clear previous content
        container.appendChild(tableElement);

    } catch (error) {
        console.error("Error loading league table:", error);
    }
});
