document.addEventListener("DOMContentLoaded", async () => {
    const pathparts = window.location.pathname.split("/");
    const saveId = pathparts.length > 2 ? pathparts[2] : null;


    const returnbtn = document.getElementById("return-btn");
    if (returnbtn) {
        returnbtn.addEventListener("click", () => {
            window.location.href = `/game/${saveId}`;
        });
    }


    response = await fetch(`/getplayerstats/${saveId}`, { method: "GET" });
    let player_stats = await response.json();

    let player_goals = player_stats.player_goals;
    let player_assists = player_stats.player_assists;

    console.log(player_assists)

    player_goals_sorted = player_goals.sort((a, b) => {
        return b.goals - a.goals;
    });

    player_assists_sorted = player_assists.sort((a, b) => {
        return b.assists - a.assists;
    });

    console.log(player_assists_sorted);

    const goals_table = document.createElement("table");
    const headerRow = document.createElement("tr");
    const headers = ["Player", "Goals"];
    headers.forEach(headerText => {
        const header = document.createElement("th");
        header.textContent = headerText;
        headerRow.appendChild(header);
    });

    goals_table.appendChild(headerRow);

    goal_count = 0;
    player_goals.forEach(async (player, index) => {
        if (goal_count >= 10) {
            return;
        }
        goal_count++;
        response2 = await fetch(`/api/routers/players/${player.player}`, { method: "GET" });
        let result = await response2.json();
        let player_name = result.name;
        const row = document.createElement("tr");
        const cells = [player_name, player.goals];
        cells.forEach(cellText => {
            const cell = document.createElement("td");
            cell.textContent = cellText;
            row.appendChild(cell);
        });
        goals_table.appendChild(row);
    });

    const container = document.getElementById("goals-container");

    container.appendChild(goals_table);

    const assists_table = document.createElement("table");

    const headerRow2 = document.createElement("tr");
    const headers2 = ["Player", "Assists"];
    headers2.forEach(headerText => {
        const header = document.createElement("th");
        header.textContent = headerText;
        headerRow2.appendChild(header);
    });
    
    assists_table.appendChild(headerRow2);

    assist_count = 0;
    player_assists.forEach(async (player, index) => {
        if (assist_count >= 10) {
            return;
        }
        assist_count++;
        response2 = await fetch("/api/routers/players/" + player.player, { method: "GET" });
        let result = await response2.json();
        let player_name = result.name;
        const row = document.createElement("tr");
        const cells = [player_name, player.assists];
        cells.forEach(cellText => {
            const cell = document.createElement("td");
            cell.textContent = cellText;
            row.appendChild(cell);
        });
        assists_table.appendChild(row);
    });

    const container2 = document.getElementById("assists-container");

    container2.appendChild(assists_table);


});