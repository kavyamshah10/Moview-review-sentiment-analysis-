const reviewInput = document.getElementById("review");
const characterCount = document.getElementById("characterCount");

const analyzeBtn = document.getElementById("analyzeBtn");

const loading = document.getElementById("loading");
const errorMessage = document.getElementById("errorMessage");

const result = document.getElementById("result");

const sentiment = document.getElementById("sentiment");
const confidence = document.getElementById("confidence");
const confidenceBar = document.getElementById("confidenceBar");


// --------------------------------------------------
// Character Counter
// --------------------------------------------------

reviewInput.addEventListener("input", function () {

    characterCount.textContent = reviewInput.value.length;

});


// --------------------------------------------------
// Analyze Sentiment
// --------------------------------------------------

async function analyzeSentiment() {

    const review = reviewInput.value.trim();


    // Clear previous messages

    errorMessage.classList.add("hidden");

    result.classList.add("hidden");


    // Check empty review

    if (review === "") {

        errorMessage.textContent =
            "Please enter a movie review.";

        errorMessage.classList.remove("hidden");

        return;
    }


    // Show loading

    loading.classList.remove("hidden");

    analyzeBtn.disabled = true;


    try {

        // ----------------------------------------------
        // Send review to Flask backend
        // ----------------------------------------------

        const response = await fetch("/predict", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                review: review
            })

        });


        // ----------------------------------------------
        // Safely read server response
        // ----------------------------------------------

        const contentType =
            response.headers.get("content-type");

        let data;


        if (
            contentType &&
            contentType.includes("application/json")
        ) {

            data = await response.json();

        } else {

            const text = await response.text();

            console.error(
                "Server returned non-JSON response:",
                text
            );

            throw new Error(
                "Server returned an unexpected response. Please check the Render logs."
            );
        }


        // ----------------------------------------------
        // Handle backend error
        // ----------------------------------------------

        if (!response.ok) {

            throw new Error(
                data.error || "Something went wrong."
            );

        }


        // ----------------------------------------------
        // Get prediction
        // ----------------------------------------------

        const predictedSentiment =
            data.sentiment;

        const predictedConfidence =
            Number(data.confidence);


        // ----------------------------------------------
        // Validate response
        // ----------------------------------------------

        if (
            !predictedSentiment ||
            Number.isNaN(predictedConfidence)
        ) {

            throw new Error(
                "Invalid prediction received from server."
            );

        }


        // ----------------------------------------------
        // Display sentiment
        // ----------------------------------------------

        sentiment.textContent =
            predictedSentiment;


        // ----------------------------------------------
        // Display confidence
        // ----------------------------------------------

        confidence.textContent =
            predictedConfidence + "%";


        // ----------------------------------------------
        // Set confidence bar
        // ----------------------------------------------

        confidenceBar.style.width =
            predictedConfidence + "%";


        // ----------------------------------------------
        // Sentiment styling
        // ----------------------------------------------

        sentiment.classList.remove(
            "positive",
            "negative"
        );


        if (predictedSentiment === "Positive") {

            sentiment.classList.add("positive");

        } else {

            sentiment.classList.add("negative");

        }


        // ----------------------------------------------
        // Show result
        // ----------------------------------------------

        result.classList.remove("hidden");

    }


    catch (error) {

        console.error(
            "Prediction error:",
            error
        );

        errorMessage.textContent =
            error.message;

        errorMessage.classList.remove("hidden");

    }


    finally {

        // Hide loading

        loading.classList.add("hidden");


        // Enable button

        analyzeBtn.disabled = false;

    }

}