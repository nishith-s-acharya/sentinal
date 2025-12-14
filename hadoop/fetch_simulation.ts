import { createClient } from "@supabase/supabase-js";
import fs from "fs";

// Load env vars manually if not in process.env (simple approach for script)
const SUPABASE_URL = process.env.VITE_SUPABASE_URL || "https://placeholder.supabase.co";
const SUPABASE_KEY = process.env.VITE_SUPABASE_ANON_KEY || process.env.VITE_SUPABASE_PUBLISHABLE_KEY || "placeholder";

// Only proceed if we have real credentials
if (SUPABASE_URL.includes("placeholder")) {
    console.log("No Supabase credentials found. Skipping simulation fetch.");
    process.exit(0);
}

const supabase = createClient(SUPABASE_URL, SUPABASE_KEY);

async function fetchPendingSimulation() {
    try {
        // Read "Simulation Requests" that we piggybacked into threat_logs
        const { data, error } = await supabase
            .from("threat_logs")
            .select("id, description, created_at")
            .eq("threat_type", "SIMULATION_REQUEST")
            .order("created_at", { ascending: false })
            .limit(1)
            .single();

        if (error && error.code !== 'PGRST116') {
            console.error("Error fetching simulation:", error);
            // Don't modify config file on network error
            return;
        }

        if (data) {
            // Check if we've already processed this ID
            let lastId = "";
            const idFilePath = "hadoop/last_sim_id.txt";
            if (fs.existsSync(idFilePath)) {
                lastId = fs.readFileSync(idFilePath, 'utf-8').trim();
            }

            if (data.id !== lastId) {
                // IT IS NEW!
                console.log(`Found NEW simulation request: ${data.description}`);

                // Parse description JSON
                try {
                    const config = JSON.parse(data.description);
                    // Write to config file for python script
                    fs.writeFileSync("hadoop/simulation_config.json", JSON.stringify(config, null, 2));

                    // Mark locally as processed
                    fs.writeFileSync(idFilePath, data.id);
                    console.log("Simulation config activated.");
                } catch (e) {
                    console.error("Failed to parse simulation config JSON", e);
                }
            } else {
                console.log("No new simulation requests (last one already processed).");
                // Ensure we don't keep running the old config forever? 
                // Actually, let's delete the config file if it's "old news" to ensure we return to random behavior
                // BUT user might want to run it multiple times? No, usually "launch" means "next run".
                // So if we have already processed it, we should DELETE the config file so log_generator defaults to random.
                if (fs.existsSync("hadoop/simulation_config.json")) {
                    fs.unlinkSync("hadoop/simulation_config.json");
                    console.log("Cleared previous simulation config.");
                }
            }
        } else {
            console.log("No simulation requests found.");
            if (fs.existsSync("hadoop/simulation_config.json")) {
                fs.unlinkSync("hadoop/simulation_config.json");
            }
        }

    } catch (e) {
        console.error("Unexpected error:", e);
    }
}

fetchPendingSimulation();
