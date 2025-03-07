document.addEventListener("DOMContentLoaded", async () => {
    const pathParts = window.location.pathname.split("/");
    const saveId = pathParts.length > 2 ? pathParts[2] : null; 

    const returnbtn = document.getElementById("return-btn");
    if (returnbtn) {
        returnbtn.addEventListener("click", () => {
            window.location.href = `/game/${saveId}`;
        });
    }


    response = await fetch(`/gettable/${saveId}`, { method: "GET" });
    let table = await response.json();
    let league_table = table.league_table;

    league_table.sort((a, b) => {
        if (b.Points !== a.Points) {
            return b.Points - a.Points;
        } else if (b.GoalDifference !== a.GoalDifference) {
            return b.GoalDifference - a.GoalDifference;
        } else {
            return a.Team - b.Team;
        }
    });

    const tableElement = document.createElement("table");
    const headerRow = document.createElement("tr");
    const headers = ["Team", "Played", "W", "D", "L", "Points", "GD", "GF", "GA"];
    headers.forEach(headerText => {
        const header = document.createElement("th");
        header.textContent = headerText;
        headerRow.appendChild(header);
    });
    tableElement.appendChild(headerRow);

    // Create rows for each team
    league_table.forEach(async (team, index) => {
        const row = document.createElement("tr");

        // Add inline styles based on the row index
        if (index === 0) {
            row.style.backgroundColor = "green";
        } else if (index >= 1 && index <= 3) {
            row.style.backgroundColor = "blue";
        } else if (index >= 4 && index <= 5) {
            row.style.backgroundColor = "orange";
        } else if (index >= 17 && index <= 19) {
            row.style.backgroundColor = "red";
        }

        let response2 = await fetch(`/api/routers/teams/${team.Team}`, { method: "GET" });
        let team_name = await response2.json();
        const cells = [team_name.name, team.Played, team.Wins, team.Draws, team.Losses, team.Points, team.GoalDifference, team.GoalsFor, team.GoalsAgainst];
        cells.forEach(cellText => {
            const cell = document.createElement("td");
            cell.textContent = cellText;
            row.appendChild(cell);
        });
        tableElement.appendChild(row);
    });

    // Append table to a container element in the HTML
    const container = document.getElementById("table-container");
    container.appendChild(tableElement);
});