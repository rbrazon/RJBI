<!DOCTYPE html>
<html>
<head>
    <title>Grade Ranking</title>
    <link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --lavender: #D5D1E9;
            --blue: #D0E4EE;
            --yellow: #F3F5A9;
            --peach: #F5CF9F;
            --pink: #F5A7A6;
        }

        *, *::before, *::after {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'DM Sans', sans-serif;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            background-color: #faf9ff;
            background-image:
                radial-gradient(ellipse at 10% 20%, var(--lavender) 0%, transparent 50%),
                radial-gradient(ellipse at 90% 80%, var(--blue) 0%, transparent 45%),
                radial-gradient(ellipse at 60% 10%, var(--yellow) 0%, transparent 35%),
                radial-gradient(ellipse at 20% 85%, var(--pink) 0%, transparent 30%);
            padding: 40px 20px;
        }

        h2 {
            font-family: 'DM Serif Display', serif;
            font-size: 2rem;
            color: #2e2a45;
            margin-bottom: 28px;
            letter-spacing: -0.01em;
        }

        h2 em {
            font-style: italic;
            color: #8b7ec8;
        }

        /* ── Input Card ── */
        .input-card {
            background: rgba(255,255,255,0.75);
            backdrop-filter: blur(18px);
            border: 1.5px solid rgba(255,255,255,0.85);
            border-radius: 24px;
            padding: 36px 40px;
            width: 100%;
            max-width: 420px;
            box-shadow: 0 8px 36px rgba(160,150,200,0.14), inset 0 1px 0 rgba(255,255,255,0.9);
            animation: cardIn 0.55s cubic-bezier(0.22,1,0.36,1) both;
            margin-bottom: 32px;
        }

        @keyframes cardIn {
            from { opacity: 0; transform: translateY(20px) scale(0.97); }
            to   { opacity: 1; transform: translateY(0) scale(1); }
        }

        .pill-badge {
            display: inline-block;
            background: var(--lavender);
            color: #6d63a8;
            font-size: 10.5px;
            font-weight: 600;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            padding: 5px 14px;
            border-radius: 100px;
            margin-bottom: 12px;
        }

        .divider {
            height: 1.5px;
            background: linear-gradient(to right, var(--lavender), var(--blue), transparent);
            border-radius: 2px;
            margin-bottom: 26px;
        }

        .field-label {
            display: block;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.09em;
            text-transform: uppercase;
            color: #7a77a0;
            margin-bottom: 8px;
            text-align: left;
        }

        input[type="text"] {
            width: 100%;
            padding: 13px 16px;
            border: 1.5px solid rgba(213,209,233,0.7);
            border-radius: 12px;
            font-family: 'DM Sans', sans-serif;
            font-size: 15px;
            color: #2e2a45;
            background: rgba(255,255,255,0.65);
            outline: none;
            margin-bottom: 18px;
            transition: border-color 0.22s, box-shadow 0.22s;
        }
        input[type="text"]:focus {
            border-color: #b0a8df;
            background: rgba(255,255,255,0.92);
            box-shadow: 0 0 0 4px rgba(176,168,223,0.18);
        }

        .name-row {
            display: flex;
            gap: 10px;
        }
        .name-row .field-group {
            flex: 1;
        }
        .name-row .field-group.mi {
            flex: 0 0 70px;
        }
        .name-row input[type="text"] {
            margin-bottom: 0;
        }
        .name-fields-wrap {
            margin-bottom: 18px;
        }

        input[type="number"] {
            width: 100%;
            padding: 13px 16px;
            border: 1.5px solid rgba(213,209,233,0.7);
            border-radius: 12px;
            font-family: 'DM Sans', sans-serif;
            font-size: 15px;
            color: #2e2a45;
            background: rgba(255,255,255,0.65);
            outline: none;
            margin-bottom: 18px;
            transition: border-color 0.22s, box-shadow 0.22s;
            -moz-appearance: textfield;
        }
        input[type="number"]::-webkit-inner-spin-button,
        input[type="number"]::-webkit-outer-spin-button { -webkit-appearance: none; }
        input[type="number"]:focus {
            border-color: #b0a8df;
            background: rgba(255,255,255,0.92);
            box-shadow: 0 0 0 4px rgba(176,168,223,0.18);
        }

        input[type="submit"] {
            width: 100%;
            padding: 14px;
            border: none;
            border-radius: 12px;
            font-family: 'DM Sans', sans-serif;
            font-size: 14.5px;
            font-weight: 600;
            color: #2e2a45;
            background: linear-gradient(135deg, var(--lavender) 0%, var(--blue) 55%, var(--yellow) 100%);
            cursor: pointer;
            box-shadow: 0 4px 16px rgba(176,168,223,0.35);
            transition: transform 0.18s, box-shadow 0.18s, filter 0.18s;
        }
        input[type="submit"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 22px rgba(176,168,223,0.42);
            filter: brightness(1.04);
        }
        input[type="submit"]:active {
            transform: translateY(0);
        }

        /* ── Result Profile Card (matches sample layout) ── */
        .profile-card {
            background: rgba(255,255,255,0.75);
            backdrop-filter: blur(18px);
            border: 2px solid #5a8a5a;
            border-radius: 14px;
            padding: 28px 28px 28px;
            width: 100%;
            max-width: 560px;
            box-shadow: 0 8px 36px rgba(160,150,200,0.14);
            animation: cardIn 0.5s cubic-bezier(0.22,1,0.36,1) both;
        }

        /* Name bar — full width top row */
        .name-bar {
            border: 1.5px solid #5a8a5a;
            border-radius: 8px;
            padding: 13px 20px;
            font-family: 'DM Sans', sans-serif;
            font-size: 15px;
            color: #2e2a45;
            margin-bottom: 16px;
            text-align: left;
            background: rgba(255,255,255,0.55);
            width: fit-content;
            min-width: 55%;
        }

        /* Bottom row: rank box + grade box + picture box */
        .info-row {
            display: flex;
            gap: 14px;
            align-items: stretch;
        }

        .rank-box,
        .grade-box {
            border: 1.5px solid #5a8a5a;
            border-radius: 8px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 18px 14px;
            min-width: 100px;
            min-height: 100px;
            background: rgba(255,255,255,0.55);
        }

        .rank-box {
            background: linear-gradient(135deg, rgba(213,209,233,0.45), rgba(208,228,238,0.35));
        }

        .grade-box {
            background: linear-gradient(135deg, rgba(243,245,169,0.45), rgba(245,207,159,0.35));
        }

        .box-label {
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            color: #7a77a0;
            margin-bottom: 6px;
        }

        .box-value {
            font-family: 'DM Serif Display', serif;
            font-size: 1.9rem;
            color: #2e2a45;
            line-height: 1;
        }

        /* Picture placeholder */
        .picture-box {
            border: 1.5px solid #5a8a5a;
            border-radius: 8px;
            min-width: 130px;
            min-height: 130px;
            flex: 1;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
            background: rgba(255,255,255,0.55);
            margin-left: auto;
        }

        .picture-box img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            border-radius: 6px;
            display: block;
        }

        .picture-placeholder {
            font-size: 13px;
            color: #9491a8;
            text-align: center;
            padding: 10px;
            font-style: italic;
        }
    </style>
</head>
<body>

<h2>Grade <em>Ranking</em> System</h2>

<!-- Input Form -->
<div class="input-card">
    <span class="pill-badge">Enter Details</span>
    <div class="divider"></div>
    <form method="post">
        <div class="name-fields-wrap">
            <label class="field-label">Full Name</label>
            <div class="name-row">
                <div class="field-group">
                    <input type="text" name="firstname" placeholder="First Name" required>
                </div>
                <div class="field-group mi">
                    <input type="text" name="mi" placeholder="M.I." maxlength="3">
                </div>
                <div class="field-group">
                    <input type="text" name="lastname" placeholder="Last Name" required>
                </div>
            </div>
        </div>
        <label class="field-label" for="grade">Enter Grade</label>
        <input type="number" id="grade" name="grade" placeholder="e.g. 95" min="0" max="100" required>
        <input type="submit" value="Check Ranking →">
    </form>
</div>

<?php
if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $firstname = htmlspecialchars($_POST["firstname"]);
    $mi        = htmlspecialchars($_POST["mi"]);
    $lastname  = htmlspecialchars($_POST["lastname"]);
    $fullname  = trim($firstname . " " . ($mi ? $mi . ". " : "") . $lastname);
    $grade = $_POST["grade"];
    $rank = "";

    if ($grade >= 93 && $grade <= 100) {
        $rank = "A";
    } elseif ($grade >= 90) {
        $rank = "A-";
    } elseif ($grade >= 87) {
        $rank = "B+";
    } elseif ($grade >= 83) {
        $rank = "B";
    } elseif ($grade >= 80) {
        $rank = "B-";
    } elseif ($grade >= 77) {
        $rank = "C+";
    } elseif ($grade >= 73) {
        $rank = "C";
    } elseif ($grade >= 70) {
        $rank = "C-";
    } elseif ($grade >= 67) {
        $rank = "D+";
    } elseif ($grade >= 63) {
        $rank = "D";
    } elseif ($grade >= 60) {
        $rank = "D-";
    } else {
        $rank = "F";
    }

    // ── OUTPUT CARD ──
    echo '<div class="profile-card">';

    // Name bar (top row)
    echo '<div class="name-bar">Name: ' . $fullname . '</div>';

    // Bottom row
    echo '<div class="info-row">';

    // Rank box
    echo '<div class="rank-box">';
    echo '<div class="box-label">Rank</div>';
    echo '<div class="box-value">' . $rank . '</div>';
    echo '</div>';

    // Grade box
    echo '<div class="grade-box">';
    echo '<div class="box-label">Grade</div>';
    echo '<div class="box-value">' . $grade . '</div>';
    echo '</div>';

    // ─────────────────────────────────────────
    // DYNAMIC PICTURE TEMPLATE
    // Replace the placeholders with your actual file names
    // ─────────────────────────────────────────
    $imageFile = "";
    switch ($rank) {
        case "A":  $imageFile = "IMAGE_FOR_A.jpg"; break;
        case "A-": $imageFile = "IMAGE_FOR_A_MINUS.jpg"; break;
        case "B+": $imageFile = "IMAGE_FOR_B_PLUS.jpg"; break;
        case "B":  $imageFile = "IMAGE_FOR_B.jpg"; break;
        case "B-": $imageFile = "IMAGE_FOR_B_MINUS.jpg"; break;
        case "C+": $imageFile = "IMAGE_FOR_C_PLUS.jpg"; break;
        case "C":  $imageFile = "IMAGE_FOR_C.jpg"; break;
        case "C-": $imageFile = "IMAGE_FOR_C_MINUS.jpg"; break;
        case "D+": $imageFile = "IMAGE_FOR_D_PLUS.jpg"; break;
        case "D":  $imageFile = "IMAGE_FOR_D.jpg"; break;
        case "D-": $imageFile = "IMAGE_FOR_D_MINUS.jpg"; break;
        case "F":  $imageFile = "IMAGE_FOR_F.jpg"; break;
        default:   $imageFile = "DEFAULT_IMAGE.jpg"; break;
    }

    // Picture box
    echo '<div class="picture-box">';
    echo '  <img src="' . $imageFile . '" alt="Student Photo"';
    echo '       onerror="this.style.display=\'none\'; this.nextElementSibling.style.display=\'block\'">';
    echo '  <span class="picture-placeholder">Picture</span>';
    echo '</div>';

    echo '</div>'; // .info-row
    echo '</div>'; // .profile-card
}
?>

</body>
</html>
