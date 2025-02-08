document.addEventListener('DOMContentLoaded',  function() {
    const pathParts = window.location.pathname.split('/');
    const saveid = pathParts[2];
    let isSimulating = false;
    btn = document.getElementById('simulate-btn');


    function parse_date(datestr){
        console.log(datestr);
        parts = datestr.split('-');
        year = parseInt(parts[2]);
        month = parseInt(parts[1]) - 1;
        day = parseInt(parts[0]);
        return new Date(year, month, day);
    }

    async function get_save(){
        let response = await fetch(`/api/routers/saves/${saveid}`, { "method": "GET" });
        let save = await response.json();
        return save
    }


    async function get_matches(){
        debugger;
        let save = await get_save();
        console.log(save);
        let team_id = save.Team;
        console.log(team_id);
        let response = await fetch(`/matches/get_matches/${team_id}`, { "method": "GET" });
        let matches = await response.json();
        return matches;
    }

    async function get_next_match(matches,date){
        let matches = await get_matches();
        
    }

    console.log('Extracted saveid:', saveid);
  
 

    async function simulate(){
        isSimulating = true;
        btn.textContent = "stop simulating";
       // let matches = await get_matches();
        let save = await get_save();
        console.log(save);
        let date = save.Updated;
        console.log(date);
        while (isSimulating){
            console.log("SIMULATING...");

            await new Promise(resolve => setTimeout(resolve, 1500));
            dateobj = parse_date(date);
            dateobj.setDate(dateobj.getDate() + 1);
            let month = dateobj.getMonth() + 1;

            date = `${dateobj.getDate()}-${dateobj.getMonth() + 1}-${dateobj.getFullYear()}`;
            console.log(date);
        }
        let response = await fetch(`/api/routers/saves/${saveid}`, {
            "method": "PUT",
            "headers": {
                "Content-Type": "application/json"
            },
            "body": JSON.stringify({ 
                "Created": "-",
                "Updated": date,
                "Team": 0})
        });
    }

    btn.addEventListener('click', function(){
        if (isSimulating){
            isSimulating = false;
            btn.textContent = "simulate";
        } else {
            simulate();
        }
    });
});
