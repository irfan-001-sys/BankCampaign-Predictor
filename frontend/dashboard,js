// =============================================
// BANKREACH DASHBOARD
// =============================================

const apiStatus = document.getElementById("api-status");

const totalElement = document.getElementById("chart-total");
const yesElement = document.getElementById("chart-yes");
const noElement = document.getElementById("chart-no");
const averageElement = document.getElementById("chart-average");

const historyBody = document.getElementById("history-body");
const refreshButton = document.getElementById("refresh-history");

let subscriptionChart = null;
let priorityChart = null;
let activityChart = null;


// =============================================
// 1. API STATUS
// =============================================

async function checkAPI() {

    try {

        const response = await fetch("/health");

        if (!response.ok) {
            throw new Error("API unavailable");
        }

        const data = await response.json();

        apiStatus.innerHTML = `
            <span class="status-dot"></span>
            API Connected
        `;

    }

    catch (error) {

        apiStatus.innerHTML = `
            <span class="status-dot"></span>
            API Offline
        `;

    }

}


// =============================================
// 2. LOAD DASHBOARD ANALYTICS
// =============================================

async function loadAnalytics() {

    try {

        const response = await fetch("/analytics");

        if (!response.ok) {
            throw new Error("Unable to load analytics");
        }

        const data = await response.json();

        updateSummary(data);

        updateSubscriptionChart(data);

        updatePriorityChart(data);

        updateActivityChart(data);

    }

    catch (error) {

        console.error("Analytics error:", error);

    }

}


// =============================================
// 3. UPDATE SUMMARY CARDS
// =============================================

function updateSummary(data) {

    totalElement.textContent = data.total_predictions;

    yesElement.textContent = data.yes_count;

    noElement.textContent = data.no_count;

    averageElement.textContent =
        data.average_probability.toFixed(2) + "%";

}


// =============================================
// 4. SUBSCRIPTION DOUGHNUT CHART
// =============================================

function updateSubscriptionChart(data) {

    const ctx = document
        .getElementById("subscriptionChart")
        .getContext("2d");

    if (subscriptionChart) {

        subscriptionChart.destroy();

    }

    subscriptionChart = new Chart(ctx, {

        type: "doughnut",

        data: {

            labels: ["Yes", "No"],

            datasets: [{

                data: [
                    data.yes_count,
                    data.no_count
                ],

                backgroundColor: [
                    "#16a37a",
                    "#d95757"
                ],

                borderWidth: 0,

                hoverOffset: 8

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            plugins: {

                legend: {

                    position: "bottom"

                }

            }

        }

    });

}


// =============================================
// 5. CUSTOMER PRIORITY CHART
// =============================================

function updatePriorityChart(data) {

    const ctx = document
        .getElementById("priorityChart")
        .getContext("2d");

    if (priorityChart) {

        priorityChart.destroy();

    }

    priorityChart = new Chart(ctx, {

        type: "bar",

        data: {

            labels: [
                "High",
                "Medium",
                "Low"
            ],

            datasets: [{

                label: "Customers",

                data: [
                    data.priority.high,
                    data.priority.medium,
                    data.priority.low
                ],

                backgroundColor: [
                    "#16a37a",
                    "#e6a23c",
                    "#718096"
                ],

                borderRadius: 7

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            plugins: {

                legend: {
                    display: false
                }

            },

            scales: {

                y: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    }

                }

            }

        }

    });

}


// =============================================
// 6. PREDICTION ACTIVITY CHART
// =============================================

function updateActivityChart(data) {

    const ctx = document
        .getElementById("activityChart")
        .getContext("2d");

    if (activityChart) {

        activityChart.destroy();

    }

    activityChart = new Chart(ctx, {

        type: "line",

        data: {

            labels: data.activity.labels,

            datasets: [

                {

                    label: "Yes Predictions",

                    data: data.activity.yes,

                    borderColor: "#16a37a",

                    backgroundColor: "rgba(22, 163, 122, 0.12)",

                    tension: 0.35,

                    fill: true

                },

                {

                    label: "No Predictions",

                    data: data.activity.no,

                    borderColor: "#d95757",

                    backgroundColor: "rgba(217, 87, 87, 0.10)",

                    tension: 0.35,

                    fill: true

                }

            ]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            interaction: {

                intersect: false,

                mode: "index"

            },

            plugins: {

                legend: {

                    position: "bottom"

                }

            },

            scales: {

                y: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    }

                }

            }

        }

    });

}


// =============================================
// 7. LOAD PREDICTION HISTORY
// =============================================

async function loadHistory() {

    try {

        historyBody.innerHTML = `
            <tr>
                <td colspan="6" class="empty-table">
                    Loading prediction history...
                </td>
            </tr>
        `;

        const response = await fetch("/history?limit=10");

        if (!response.ok) {

            throw new Error("History loading failed");

        }

        const data = await response.json();

        displayHistory(data.records);

    }

    catch (error) {

        console.error("History error:", error);

        historyBody.innerHTML = `
            <tr>
                <td colspan="6" class="empty-table">
                    Unable to load prediction history.
                </td>
            </tr>
        `;

    }

}


// =============================================
// 8. DISPLAY HISTORY TABLE
// =============================================

function displayHistory(records) {

    if (!records || records.length === 0) {

        historyBody.innerHTML = `
            <tr>
                <td colspan="6" class="empty-table">
                    No predictions recorded yet.
                </td>
            </tr>
        `;

        return;

    }

    historyBody.innerHTML = records.map(record => {

        const subscriptionClass =
            record.subscription.toLowerCase() === "yes"
                ? "subscription-yes"
                : "subscription-no";

        const priorityClass =
            "priority-" + record.priority.toLowerCase();

        const date = new Date(record.created_at);

        const formattedDate = date.toLocaleString();

        return `

            <tr>

                <td>${record.id}</td>

                <td>${formattedDate}</td>

                <td>${record.age}</td>

                <td class="${subscriptionClass}">
                    ${record.subscription}
                </td>

                <td>
                    ${Number(record.probability).toFixed(2)}%
                </td>

                <td class="${priorityClass}">
                    ${record.priority}
                </td>

            </tr>

        `;

    }).join("");

}


// =============================================
// 9. REFRESH DASHBOARD
// =============================================

async function refreshDashboard() {

    await checkAPI();

    await loadAnalytics();

    await loadHistory();

}


// =============================================
// 10. REFRESH BUTTON
// =============================================

refreshButton.addEventListener(
    "click",
    refreshDashboard
);


// =============================================
// 11. INITIAL LOAD
// =============================================

document.addEventListener(
    "DOMContentLoaded",
    refreshDashboard
);
