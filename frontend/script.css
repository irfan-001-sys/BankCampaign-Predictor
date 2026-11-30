// =====================================================
// BANKREACH - PREDICTION JAVASCRIPT
// =====================================================


// 1. GET HTML ELEMENTS

const form = document.getElementById("prediction-form");

const apiStatus = document.getElementById("api-status");

const predictButton = document.getElementById("predict-button");

const resultPlaceholder = document.getElementById("result-placeholder");

const resultContent = document.getElementById("result-content");

const resultStatus = document.getElementById("result-status");

const probabilityValue = document.getElementById("probability-value");

const probabilityBar = document.getElementById("probability-bar");

const subscriptionValue = document.getElementById("subscription-value");

const priorityValue = document.getElementById("priority-value");

const resultThreshold = document.getElementById("result-threshold");

const recommendation = document.getElementById("recommendation");

const errorBox = document.getElementById("error-box");

const historyBody = document.getElementById("history-body");

const refreshButton = document.getElementById("refresh-history");


// =====================================================
// 2. CHECK API CONNECTION
// =====================================================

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


// =====================================================
// 3. DISPLAY ERROR
// =====================================================

function showError(message) {

    errorBox.textContent = message;

    errorBox.classList.remove("hidden");

}


// =====================================================
// 4. HIDE ERROR
// =====================================================

function hideError() {

    errorBox.textContent = "";

    errorBox.classList.add("hidden");

}


// =====================================================
// 5. GENERATE CUSTOMER PREDICTION
// =====================================================

form.addEventListener("submit", async function(event) {

    event.preventDefault();

    hideError();

    predictButton.disabled = true;

    predictButton.innerHTML = "Generating...";


    try {

        // Get customer form data

        const formData = new FormData(form);

        const customerData = {};


        formData.forEach((value, key) => {

            customerData[key] = value;

        });


        // Convert numeric inputs

        customerData.age = Number(customerData.age);

        customerData.campaign = Number(customerData.campaign);

        customerData.previous = Number(customerData.previous);


        // Send request to backend

        const response = await fetch("/predict", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(customerData)

        });


        const data = await response.json();


        if (!response.ok) {

            throw new Error(
                data.detail || "Prediction failed"
            );

        }


        // Display prediction

        displayPrediction(data);


        // Refresh prediction history

        await loadHistory();


    }

    catch (error) {

        console.error("Prediction error:", error);

        showError(error.message);

    }

    finally {

        predictButton.disabled = false;

        predictButton.innerHTML = `
            <span>Generate prediction</span>
            <span aria-hidden="true">→</span>
        `;

    }

});


// =====================================================
// 6. DISPLAY PREDICTION RESULT
// =====================================================

function displayPrediction(data) {

    resultPlaceholder.classList.add("hidden");

    resultContent.classList.remove("hidden");

    errorBox.classList.add("hidden");


    // Prediction result

    resultStatus.textContent = data.prediction;


    // Subscription probability

    probabilityValue.textContent = Number(
        data.probability
    ).toFixed(2);


    // Progress bar

    probabilityBar.style.width =
        data.probability + "%";


    // Subscription decision

    subscriptionValue.textContent =
        data.subscription;


    subscriptionValue.className =
        data.subscription.toLowerCase() === "yes"
            ? "subscription-yes"
            : "subscription-no";


    // Customer priority

    priorityValue.textContent =
        data.priority;


    priorityValue.className =
        "priority-" + data.priority.toLowerCase();


    // Threshold

    resultThreshold.textContent =
        data.threshold;


    // Recommendation

    if (data.priority === "High") {

        recommendation.textContent =
            "High-priority customer. Consider contacting this customer first.";

    }

    else if (data.priority === "Medium") {

        recommendation.textContent =
            "Medium-priority customer. Consider contacting this customer after high-priority leads.";

    }

    else {

        recommendation.textContent =
            "Low-priority customer. Focus campaign resources on customers with stronger subscription potential first.";

    }

}


// =====================================================
// 7. LOAD PREDICTION HISTORY
// =====================================================

async function loadHistory() {

    try {

        const response = await fetch("/history?limit=10");


        if (!response.ok) {

            throw new Error("Unable to load history");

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


// =====================================================
// 8. DISPLAY HISTORY TABLE
// =====================================================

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


        const formattedDate = new Date(
            record.created_at
        ).toLocaleString();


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


// =====================================================
// 9. REFRESH HISTORY BUTTON
// =====================================================

refreshButton.addEventListener("click", function() {

    loadHistory();

});


// =====================================================
// 10. RESET FORM
// =====================================================

form.addEventListener("reset", function() {

    hideError();

    resultContent.classList.add("hidden");

    resultPlaceholder.classList.remove("hidden");

});


// =====================================================
// 11. INITIAL PAGE LOAD
// =====================================================

document.addEventListener("DOMContentLoaded", function() {

    checkAPI();

    loadHistory();

});
