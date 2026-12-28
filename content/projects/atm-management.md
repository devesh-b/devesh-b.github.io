---
layout: project
title: "ATM Management System"
description: "A Python ATM simulation that uses face recognition as the passcode, with Tkinter, OpenCV and MySQL."
category: "Software"
tags: [Python, OpenCV, Tkinter, MySQL, NumPy]
link: "https://github.com/devesh-b/ATM-Management"
---

## Overview

A desktop ATM simulation in which the user's face replaces the PIN. A three-person course project at PES University.

Source: [github.com/devesh-b/ATM-Management](https://github.com/devesh-b/ATM-Management)

## How a session works

<figure>
<svg viewBox="0 0 560 200" role="img" aria-label="Flow from sign-up to transaction" style="width:100%;max-width:560px;font-family:monospace;font-size:12px" fill="none" stroke="currentColor" stroke-width="1.3">
<rect x="10" y="20" width="130" height="40" rx="5"/><text x="75.0" y="44.0" text-anchor="middle" fill="currentColor" stroke="none">Sign up</text>
<rect x="210" y="20" width="130" height="40" rx="5"/><text x="275.0" y="44.0" text-anchor="middle" fill="currentColor" stroke="none">Capture faces</text>
<rect x="410" y="20" width="140" height="40" rx="5"/><text x="480.0" y="44.0" text-anchor="middle" fill="currentColor" stroke="none">Train LBPH</text>
<rect x="410" y="140" width="140" height="40" rx="5"/><text x="480.0" y="164.0" text-anchor="middle" fill="currentColor" stroke="none">Recognise face</text>
<rect x="210" y="140" width="130" height="40" rx="5"/><text x="275.0" y="164.0" text-anchor="middle" fill="currentColor" stroke="none">Choose account</text>
<rect x="10" y="140" width="130" height="40" rx="5"/><text x="75.0" y="164.0" text-anchor="middle" fill="currentColor" stroke="none">Withdraw/deposit</text>
<path d="M140 40H204"/><path d="M210 40l-7 -4v8z" fill="currentColor" stroke="none"/>
<path d="M340 40H404"/><path d="M410 40l-7 -4v8z" fill="currentColor" stroke="none"/>
<path d="M480 60V134"/><path d="M480 140l-4 -7h8z" fill="currentColor" stroke="none"/>
<path d="M410 160H346"/><path d="M340 160l7 -4v8z" fill="currentColor" stroke="none"/>
<path d="M210 160H146"/><path d="M140 160l7 -4v8z" fill="currentColor" stroke="none"/>
</svg>
<figcaption>Flow from sign-up to transaction.</figcaption>
</figure>

## Face recognition

| Step | Implementation |
|---|---|
| Detection | OpenCV Haar cascade for frontal faces |
| Enrolment | About 310 grey-scale face crops captured from the webcam |
| Training | One LBPH (local binary pattern histogram) recogniser per user, saved as XML |
| Login | Each frame scored as 100 minus the LBPH distance; above 40 counts as a match, otherwise unknown |
| Decision | Matches and misses are tallied, and the account opens if matches outnumber misses |

<figure><img src="/assets/images/atm-start.png" alt="Sign-up and login screen" style="max-width:min(100%,420px)"><figcaption>Start screen.</figcaption></figure>

A separate recogniser is trained for each user, so login is a check against the selected person's model rather than a search over everyone. LBPH compares local texture histograms, which is light enough to run on a laptop webcam without a GPU.

## Accounts and database

A MySQL table holds one row per user:

| Field | Content |
|---|---|
| `acct_no` | Generated customer ID |
| `name` | Name entered at sign-up |
| `amt_savings` | Savings balance |
| `amt_checkings` | Checking balance |

New accounts are seeded with random amounts for the simulation. After login the user picks an account and then withdraws or deposits.

- Withdrawals must be multiples of 10, up to Rs. 10,000 and within the balance, with a confirmation prompt first.
- A short delay stands in for cash dispensing and note validation.
- Deposits are limited to Rs. 50,000.
- Database queries pass user values as parameters.

<figure><img src="/assets/images/atm-account.png" alt="Account screen with balance and actions" style="max-width:min(100%,420px)"><figcaption>Account screen.</figcaption></figure>

## Modules

| File | Role |
|---|---|
| `app_gui.py` | Start, sign-up and login screens, and account creation |
| `gui.py` | Account, withdrawal and deposit screens |
| `schema.sql` | Database table |
| `create_dataset.py` | Face capture |
| `create_classifier.py` | LBPH training |
| `Detector.py` | Live recognition and login decision |

## Limitations and next steps

- Face matching from a webcam has no liveness check, so this is a demonstration and not a secure login.
- The image files and face-detection model that the app loads are not in the repository.

The report lists data encryption, a PIN as a second factor and further biometrics as future work.
