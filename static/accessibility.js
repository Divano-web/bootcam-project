/* =========================================================
   CLINICQUEUE ACCESSIBILITY SYSTEM
   4 FEATURES:
   1. Color Inversion
   2. Large Text
   3. Read Page Aloud
   4. High Contrast
========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    /* =====================================================
       GET ELEMENTS
    ===================================================== */

    const toggleButton =
        document.getElementById("accessibilityToggle");

    const panel =
        document.getElementById("accessibilityPanel");

    const inversionButton =
        document.getElementById("inversionOption");

    const textButton =
        document.getElementById("textOption");

    const readButton =
        document.getElementById("readOption");

    const contrastButton =
        document.getElementById("contrastOption");

    const resetButton =
        document.getElementById("accessibilityReset");


    /* =====================================================
       SAFETY CHECK
    ===================================================== */

    if (!toggleButton || !panel) {

        console.error(
            "ClinicQueue Accessibility: Required HTML elements not found."
        );

        return;
    }


    /* =====================================================
       OPEN / CLOSE ACCESSIBILITY PANEL
    ===================================================== */

    toggleButton.addEventListener("click", function (event) {

        event.stopPropagation();

        panel.classList.toggle("open");

    });


    /* =====================================================
       PREVENT PANEL CLICK FROM CLOSING IT
    ===================================================== */

    panel.addEventListener("click", function (event) {

        event.stopPropagation();

    });


    /* =====================================================
       CLOSE PANEL WHEN CLICKING OUTSIDE
    ===================================================== */

    document.addEventListener("click", function () {

        panel.classList.remove("open");

    });


    /* =====================================================
       COLOR INVERSION
    ===================================================== */

    if (inversionButton) {

        inversionButton.addEventListener("click", function () {

            const body = document.body;

            const enabled =
                body.classList.contains(
                    "accessibility-inverted"
                );


            /* Remove other visual modes */

            body.classList.remove(
                "accessibility-large-text",
                "accessibility-high-contrast"
            );


            if (enabled) {

                body.classList.remove(
                    "accessibility-inverted"
                );

                localStorage.removeItem(
                    "clinicqueue_accessibility"
                );

            } else {

                body.classList.add(
                    "accessibility-inverted"
                );

                localStorage.setItem(
                    "clinicqueue_accessibility",
                    "inverted"
                );

            }


            updateActiveButtons();

        });

    }


    /* =====================================================
       LARGE TEXT
    ===================================================== */

    if (textButton) {

        textButton.addEventListener("click", function () {

            const body = document.body;

            const enabled =
                body.classList.contains(
                    "accessibility-large-text"
                );


            body.classList.remove(
                "accessibility-inverted",
                "accessibility-high-contrast"
            );


            if (enabled) {

                body.classList.remove(
                    "accessibility-large-text"
                );

                localStorage.removeItem(
                    "clinicqueue_accessibility"
                );

            } else {

                body.classList.add(
                    "accessibility-large-text"
                );

                localStorage.setItem(
                    "clinicqueue_accessibility",
                    "large-text"
                );

            }


            updateActiveButtons();

        });

    }


    /* =====================================================
       HIGH CONTRAST
    ===================================================== */

    if (contrastButton) {

        contrastButton.addEventListener("click", function () {

            const body = document.body;

            const enabled =
                body.classList.contains(
                    "accessibility-high-contrast"
                );


            body.classList.remove(
                "accessibility-inverted",
                "accessibility-large-text"
            );


            if (enabled) {

                body.classList.remove(
                    "accessibility-high-contrast"
                );

                localStorage.removeItem(
                    "clinicqueue_accessibility"
                );

            } else {

                body.classList.add(
                    "accessibility-high-contrast"
                );

                localStorage.setItem(
                    "clinicqueue_accessibility",
                    "high-contrast"
                );

            }


            updateActiveButtons();

        });

    }


    /* =====================================================
       READ PAGE ALOUD
    ===================================================== */

    if (readButton) {

        readButton.addEventListener("click", function () {

            if (!("speechSynthesis" in window)) {

                alert(
                    "Your browser does not support text-to-speech."
                );

                return;
            }


            /* Stop current speech */

            speechSynthesis.cancel();


            const pageText =
                document.body.innerText;


            const speech =
                new SpeechSynthesisUtterance(
                    pageText
                );


            speech.rate = 0.9;
            speech.pitch = 1;
            speech.volume = 1;


            /* Try to use English voice */

            const voices =
                speechSynthesis.getVoices();


            const englishVoice =
                voices.find(function (voice) {

                    return voice.lang
                        .toLowerCase()
                        .startsWith("en");

                });


            if (englishVoice) {

                speech.voice =
                    englishVoice;

            }


            speechSynthesis.speak(
                speech
            );


            readButton.classList.add(
                "active"
            );


            speech.onend = function () {

                readButton.classList.remove(
                    "active"
                );

            };

        });

    }


    /* =====================================================
       RESET ACCESSIBILITY
    ===================================================== */

    if (resetButton) {

        resetButton.addEventListener("click", function () {

            document.body.classList.remove(
                "accessibility-inverted",
                "accessibility-large-text",
                "accessibility-high-contrast"
            );


            localStorage.removeItem(
                "clinicqueue_accessibility"
            );


            if ("speechSynthesis" in window) {

                speechSynthesis.cancel();

            }


            updateActiveButtons();


            panel.classList.remove(
                "open"
            );

        });

    }


    /* =====================================================
       UPDATE ACTIVE BUTTONS
    ===================================================== */

    function updateActiveButtons() {

        document
            .querySelectorAll(
                ".accessibility-option"
            )
            .forEach(function (button) {

                button.classList.remove(
                    "active"
                );

            });


        if (
            document.body.classList.contains(
                "accessibility-inverted"
            )
        ) {

            if (inversionButton) {

                inversionButton.classList.add(
                    "active"
                );

            }

        }


        if (
            document.body.classList.contains(
                "accessibility-large-text"
            )
        ) {

            if (textButton) {

                textButton.classList.add(
                    "active"
                );

            }

        }


        if (
            document.body.classList.contains(
                "accessibility-high-contrast"
            )
        ) {

            if (contrastButton) {

                contrastButton.classList.add(
                    "active"
                );

            }

        }

    }


    /* =====================================================
       RESTORE SAVED SETTING
    ===================================================== */

    const saved =
        localStorage.getItem(
            "clinicqueue_accessibility"
        );


    if (saved === "inverted") {

        document.body.classList.add(
            "accessibility-inverted"
        );

    }

    else if (saved === "large-text") {

        document.body.classList.add(
            "accessibility-large-text"
        );

    }

    else if (saved === "high-contrast") {

        document.body.classList.add(
            "accessibility-high-contrast"
        );

    }


    updateActiveButtons();

});