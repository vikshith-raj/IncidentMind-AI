
const API_URL = "http://127.0.0.1:8000";

let currentIncidentId = null;
let totalInvestigations = 0;
let criticalCount = 0;

// Analyze production incident
async function analyzeIncident() {
    const logs = document.getElementById("logs").value.trim();
    const button = document.getElementById("analyzeBtn");
    const status = document.getElementById("statusMessage");

    if (!logs) {
        status.textContent = "Please enter production logs first.";
        return;
    }

    button.disabled = true;
    button.textContent = "Analyzing...";
    status.textContent = "AI is investigating the incident...";

    try {
        const response = await fetch(`${API_URL}/analyze`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ logs })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Analysis failed.");
        }

        currentIncidentId = data.incident_id;
        totalInvestigations++;

        const analysis = data.incident_analysis || "";
        const severityMatch = analysis.match(
            /severity\s*[:\-]\s*(critical|high|medium|low)/i
        );

        const severity = severityMatch
            ? severityMatch[1].toUpperCase()
            : "REVIEW REQUIRED";

        if (severity === "CRITICAL") {
            criticalCount++;
        }

        document.getElementById("totalIncidents").textContent =
            totalInvestigations;

        document.getElementById("criticalIncidents").textContent =
            criticalCount;

        document.getElementById("severity").textContent = severity;

        document.getElementById("analysisResult").textContent = analysis;

        const memories = data.historical_memories || [];

        document.getElementById("memoryCount").textContent =
            memories.length;

        document.getElementById("memoryResults").textContent =
            memories.length
                ? memories.map((item, index) =>
                    `${index + 1}. ${item}`
                  ).join("\n\n")
                : "No similar historical incidents found.";

        status.textContent = data.memory_saved
            ? "Analysis completed. Incident stored in Hindsight memory."
            : "Analysis completed. Memory storage needs attention.";

    } catch (error) {
        status.textContent = "Error: " + error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Analyze Incident →";
    }
}


// Submit engineer feedback
async function submitFeedback() {
    const button = document.getElementById("feedbackBtn");
    const status = document.getElementById("feedbackStatus");

    if (!currentIncidentId) {
        status.textContent =
            "Please analyze an incident before submitting feedback.";
        return;
    }

    const outcome = document.getElementById("outcome").value;
    const notes = document.getElementById("feedbackNotes").value.trim();

    button.disabled = true;
    button.textContent = "Saving feedback...";

    try {
        const response = await fetch(`${API_URL}/feedback`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                incident_id: currentIncidentId,
                outcome: outcome,
                notes: notes
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Feedback could not be saved.");
        }

        status.textContent = data.message;
        currentIncidentId = null;

        document.getElementById("feedbackNotes").value = "";

    } catch (error) {
        status.textContent = "Error: " + error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Save Engineer Feedback";
    }
}
