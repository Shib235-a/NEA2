document.addEventListener('DOMContentLoaded', function () {
    const pathParts = window.location.pathname.split('/');
    const saveid = pathParts[2];
    let isSimulating = false;
    const btn = document.getElementById('simulate-btn');
    const statusDisplay = document.getElementById('status-display');
    const returnbtn = document.getElementById('return-btn');

    if (returnbtn) {
        returnbtn.addEventListener("click", () => {
            window.location.href = `/game/${saveid}`;
        });
    }

    function parse_date(datestr) {
        const parts = datestr.split('-');
        return new Date(parseInt(parts[0]), parseInt(parts[1]) - 1, parseInt(parts[2]));
    }

    async function get_team(team_id) {
        try {
            let response = await fetch(`/api/routers/teams/${team_id}`, { method: "GET" });
            let team = await response.json();
            return team.name || "Unknown Team";
        } catch (error) {
            console.error("Error fetching team:", error);
            return "Unknown Team";
        }
    }

    async function get_save() {
        let response = await fetch(`/api/routers/saves/${saveid}`, { method: "GET" });
        return await response.json();
    }

    async function get_other_matches(save){
        let team_id = save.Team;
        let response = await fetch(`/matches/get_other_matches/${team_id}`, { method: "GET" });
        let matches = await response.json();
        matches.forEach(match => match.Date = parse_date(match.Date));
        matches.sort((a, b) => a.Date - b.Date);
        return matches;
    }


    async function get_matches(save) {
        let team_id = save.Team;
        let response = await fetch(`/matches/get_matches/${team_id}`, { method: "GET" });
        let matches_pack = await response.json();
        let matches = matches_pack.home_matches.concat(matches_pack.away_matches);
        matches.forEach(match => match.Date = parse_date(match.Date));
        matches.sort((a, b) => a.Date - b.Date);
        return matches;
    }

    async function get_next_match(date, matches) {
        return matches.find(match => match.Date >= parse_date(date)) || null;
    }

    async function simulate_match(match_id,home_team,away_team,date) {
        let response1 = await fetch("/teammanagement/startingxi/getstartingxi")
        let body = await response1.json();
        let startingxi = body["starting_XI"];
        let teamlength = startingxi.GK.length + startingxi.DEF.length + startingxi.MID.length + startingxi.ATT.length;
        if (teamlength < 11) {
            alert("You need to set your starting XI before simulating a match.");
            return;
        }
        else{
            let response = await fetch (`/simulate/simulatematch/${saveid}/${match_id}` , { method: "POST" ,body: JSON.stringify(startingxi)});
            let values = await response.json();
            console.log(values);
            let home_goals = parseInt(values.home_goals);
            let away_goals = parseInt(values.away_goals);
    
            let home_scorers = values.home_scorers.length > 0 ? values.home_scorers.map(player => player.name).join(', ') : "None";
        
            let away_scorers = values.away_scorers.length > 0 ? values.away_scorers.map(player => player.name).join(', ') : "None";
        
            let home_assisters = values.home_assisters.length > 0 ? values.home_assisters.map(player => player.name).join(', ') : "None";
        
            let away_assisters = values.away_assisters.length > 0 ? values.away_assisters.map(player => player.name).join(', ') : "None";


    
            // Update the UI with the match result
            statusDisplay.innerHTML = `
                <p class="match-day">🏆 MATCH RESULT 🏆</p>
                <p><strong>${home_team} ${home_goals} - ${away_goals} ${away_team}</strong></p>
                <p>⚽ Scorers:</p>
                <p>${home_team}: ${home_scorers}</p>
                <p>${away_team}: ${away_scorers}</p>
                <p>🎯 Assisters:</p>
                <p>${home_team}: ${home_assisters}</p>
                <p>${away_team}: ${away_assisters}</p>
            `;

            let dateobj = parse_date(date);
            dateobj.setDate(dateobj.getDate() + 1);
            date = `${dateobj.getFullYear()}-${String(dateobj.getMonth() + 1).padStart(2, '0')}-${String(dateobj.getDate()).padStart(2, '0')}`;

            await fetch(`/api/routers/saves/${saveid}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ Created: "-", Updated: date, Team: 0 })
            });

            let matchButton = document.getElementById("simulate-match-btn");
            matchButton.remove();
            btn.style.display = "block";
            btn.textContent = "Start Simulation";
        }

    }

    async function simulate() {
        isSimulating = true;
        btn.textContent = "Stop Simulation";
        statusDisplay.textContent = "Simulating...";

        let save = await get_save();
        let date = save.Updated;
        let matches = await get_matches(save);
        let other_matches = await get_other_matches(save);

        while (isSimulating) {
            let next_match = await get_next_match(date, matches);
            let day_matches = [];
            other_matches.forEach(match => {if (match.Date - parse_date(date) === 0) day_matches.push(match)});
            if (day_matches.length > 0) {
                for (let i = 0; i < day_matches.length; i++) {
                    let match_id = day_matches[i].id;
                    await fetch(`/simulate/simulateothermatch/${saveid}/${match_id}`, { method: "POST" });
                }
            }



            if (!next_match) {
                statusDisplay.innerHTML = `<p class="match-day">🏁 No More Matches Left</p>`;
                btn.textContent = "Restart Simulation";
                isSimulating = false;
                return;
            }

            let match_date = next_match.Date;
            statusDisplay.innerHTML = `<p>📅 Current Date: <strong>${date}</strong></p>`;

            if (match_date - parse_date(date) === 0) {
                let home_team = await get_team(next_match.HomeTeam);
                let away_team = await get_team(next_match.AwayTeam);
                let matchButton = document.createElement("button");
                matchButton.textContent = "Simulate Match";
                matchButton.id = "simulate-match-btn";
                let div  = document.getElementsByClassName("container")[0];
                console.log(div);
                div.insertBefore(matchButton,div.children[2]);



                statusDisplay.innerHTML = `<p class="match-day">⚠️ MATCH DAY! ⚠️</p>
                                           <p>${home_team} 🆚 ${away_team}</p>`;
                btn.style.display = "none";
                isSimulating = false;

                matchButton.addEventListener("click", function () {
                    simulate_match(next_match.id,home_team,away_team,date);
                });

                return;
            }

            await new Promise(resolve => setTimeout(resolve, 1500));
            let dateobj = parse_date(date);
            dateobj.setDate(dateobj.getDate() + 1);
            date = `${dateobj.getFullYear()}-${String(dateobj.getMonth() + 1).padStart(2, '0')}-${String(dateobj.getDate()).padStart(2, '0')}`;
        }

        await fetch(`/api/routers/saves/${saveid}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ Created: "-", Updated: date, Team: 0 })
        });
    }

    btn.addEventListener('click', function () {
        if (isSimulating) {
            isSimulating = false;
            btn.textContent = "Start Simulation";
            statusDisplay.textContent = "Simulation stopped.";
        } else {
            simulate();
        }
    });
});
