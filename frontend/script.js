
// =========================================================
// BANKREACH - BANKING CAMPAIGN DASHBOARD
// =========================================================

const API_BASE_URL = window.location.origin;

// HTML Elements
const form = document.getElementById("prediction-form");
const predictButton = document.getElementById("predict-button");

const resultPlaceholder = document.getElementById("result-placeholder");
const resultContent = document.getElementById("result-content");

const errorBox = document.getElementById("error-box");
const historyBody = document.getElementById("history-body");
const apiStatus = document.getElementById("api-status");


// =========================================================
// 1. API STATUS
// =========================================================

function updateApiStatus(isOnline) {

    if (!apiStatus) return;

    apiStatus.innerHTML = isOnline
        ? '<span class="status-dot"></span> API Connected'
        : '<span class="status-dot"></span> API Offline';

    apiStatus.style.color = isOnline ? "#16a36a" : "#c34b55";
}


async function checkApi() {

    try {

        const response = await fetch(`${API_BASE_URL}/health`, {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("API connection failed");
        }

        const data = await response.json();

        if (data.status === "healthy" && data.model_loaded) {

            updateApiStatus(true);

            const thresholdElement =
                document.getElementById("threshold-value");

            if (thresholdElement) {
                thresholdElement.textContent =
                    Number(data.threshold).toFixed(2);
            }

            return true;
        }

        throw new Error("Model not loaded");

    } catch (error) {

        console.error("API Error:", error);

        updateApiStatus(false);

        return false;
    }
}


// =========================================================
// 2. ERROR DISPLAY
// =========================================================

function showError(message) {

    if (!errorBox) return;

    errorBox.textContent = message;
    errorBox.classList.remove("hidden");

    if (resultContent) {
        resultContent.classList.add("hidden");
    }

    if (resultPlaceholder) {
        resultPlaceholder.classList.add("hidden");
    }
}


// =========================================================
// 3. DISPLAY PREDICTION
// =========================================================

function displayResult(data) {

    if (!resultContent || !resultPlaceholder) return;

    resultPlaceholder.classList.add("hidden");

    if (errorBox) {
        errorBox.classList.add("hidden");
    }

    resultContent.classList.remove("hidden");

    const isYes = data.subscription === "Yes";

    document.getElementById("result-status").textContent =
        data.prediction;

    document.getElementById("result-status")
        .classList.toggle("negative", !isYes);

    const probability = Number(data.probability);

    document.getElementById("probability-value").textContent =
        probability.toFixed(2);

    document.getElementById("probability-bar").style.width =
        `${Math.max(0, Math.min(100, probability))}%`;

    document.getElementById("subscription-value").textContent =
        data.subscription;

    const priorityElement =
        document.getElementById("priority-value");

    priorityElement.textContent = data.priority;

    priorityElement.className =
        `priority-${data.priority.toLowerCase()}`;

    document.getElementById("result-threshold").textContent =
        Number(data.threshold).toFixed(2);

    document.getElementById("recommendation").textContent =
        data.priority === "High"
            ? "High-priority lead: Contact this customer early in the campaign."
            : data.priority === "Medium"
                ? "Medium-priority lead: Contact after high-priority customers."
                : "Low-priority lead: This customer is less likely to subscribe at the current threshold.";
}


// =========================================================
// 4. CUSTOMER PREDICTION
// =========================================================

// Attach prediction event only if the form exists.

if (form) {

    form.addEventListener("submit", async (event) => {

        event.preventDefault();

        if (errorBox) {
            errorBox.classList.add("hidden");
        }

        const formData = new FormData(form);

        const customer = Object.fromEntries(formData.entries());

        ["age", "campaign", "previous"].forEach(key => {
            customer[key] = Number(customer[key]);
        });

        predictButton.disabled = true;

        predictButton.querySelector("span").textContent =
            "Predicting...";

        try {

            const response = await fetch("/predict", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(customer)

            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    typeof data.detail === "string"
                        ? data.detail
                        : JSON.stringify(data.detail || "Prediction failed")
                );
            }

            updateApiStatus(true);

            displayResult(data);

            await loadHistory();

        } catch (error) {

            console.error("Prediction Error:", error);

            showError(error.message);

        } finally {

            predictButton.disabled = false;

            predictButton.querySelector("span").textContent =
                "Generate prediction";
        }

    });


    // RESET FORM

    form.addEventListener("reset", () => {

        if (resultContent) {
            resultContent.classList.add("hidden");
        }

        if (errorBox) {
            errorBox.classList.add("hidden");
        }

        if (resultPlaceholder) {
            resultPlaceholder.classList.remove("hidden");
        }

    });

}


// =========================================================
// 5. PREDICTION HISTORY
// =========================================================

async function loadHistory() {

    if (!historyBody) return;

    historyBody.innerHTML = `
        <tr>
            <td colspan="6" class="empty-table">
                Loading prediction history...
            </td>
        </tr>
    `;

    try {

        const response = await fetch("/history?limit=100", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Unable to fetch prediction history");
        }

        const data = await response.json();

        if (!data.records || data.records.length === 0) {

            historyBody.innerHTML = `
                <tr>
                    <td colspan="6" class="empty-table">
                        No predictions recorded yet.
                    </td>
                </tr>
            `;

            return;
        }

        historyBody.innerHTML = "";

        data.records.forEach(record => {

            const row = document.createElement("tr");

            const date = new Date(record.created_at);

            const values = [
                `#${record.id}`,
                date.toLocaleString(),
                record.age,
                record.subscription,
                `${Number(record.probability).toFixed(2)}%`,
                record.priority
            ];

            values.forEach((value, index) => {

                const cell = document.createElement("td");

                cell.textContent = value;

                if (index === 3) {
                    cell.classList.add(
                        record.subscription === "Yes"
                            ? "subscription-yes"
                            : "subscription-no"
                    );
                }

                if (index === 5) {
                    cell.classList.add(
                        `priority-${String(record.priority).toLowerCase()}`
                    );
                }

                row.appendChild(cell);

            });

            historyBody.appendChild(row);

        });

    } catch (error) {

        console.error("History Error:", error);

        historyBody.innerHTML = `
            <tr>
                <td colspan="6" class="empty-table">
                    History is currently unavailable.
                    Please try refreshing.
                </td>
            </tr>
        `;

    }
}


// =========================================================
// 6. REFRESH HISTORY
// =========================================================

const refreshButton =
    document.getElementById("refresh-history");

if (refreshButton) {

    refreshButton.addEventListener("click", loadHistory);

}


// =========================================================
// 7. INITIALIZE APPLICATION
// =========================================================

async function initializeDashboard() {

    console.log("BankReach Initializing...");

    await checkApi();

    await loadHistory();

    console.log("BankReach Ready");

}

initializeDashboard();
