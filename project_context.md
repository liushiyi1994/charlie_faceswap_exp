# Charlie's Tale

## Project Summary

Charlie’s Tale is a mobile-first AI image generation experience that transforms user selfies into stylized marble Greek-statue portraits.

The system is designed for:
- high-concurrency public web traffic
- localized global deployment
- short-lifecycle image delivery
- cloud-hosted inference
- shareable social-media-ready outputs

This document describes the expected system behavior, input/output contracts, visual targets, and engineering constraints for building a new AI generation pipeline.

---

# Core Objective

Generate a stylized Greek marble bust portrait from a single user selfie while preserving:
- facial identity
- recognizable likeness
- cinematic composition quality

The output should look like:
- a classical Greek marble statue
- chest-up bust composition
- stylized but recognizable
- highly shareable on social media

---

# Primary Input

## User Selfie

The system receives:
- one front-facing selfie image
- mobile-originated image
- JPEG/PNG/WebP compatible

### Expected Characteristics
- single dominant face
- visible facial features
- sufficient lighting
- no extreme occlusion

### Input Variations Expected
- different races
- genders
- hairstyles
- glasses
- facial hair
- various lighting conditions
- multiple camera qualities
- portrait or slightly off-angle poses

---

# Expected Output

## Final Generated Portrait

The system outputs:
- one stylized portrait image
- optimized for mobile viewing/sharing
- downloadable image asset

---

# Output Style Requirements

## Core Visual Style

The generated image should resemble:
- Greek marble statue
- cinematic bust sculpture
- museum-style portrait
- mythological/classical aesthetic

---

# Identity Preservation Requirements

The output must preserve:
- facial identity
- face geometry
- recognizable likeness
- approximate age
- gender presentation

The system should NOT:
- completely redesign the person
- heavily drift identity
- over-stylize facial structure

---

# Statue Transformation Requirements

The output should include:

## Marble Features
- carved marble texture
- stone surface appearance
- subtle marble veins
- sculpted facial simplification

## Eyes
- white blank eyes
- no pupils
- no realistic eyeballs

## Hair / Facial Hair
- simplified sculpted hair
- reduced strand-level detail
- statue-like eyebrow treatment
- simplified beard/mustache detail

## Expression
- neutral classical expression
- calm heroic look
- minimal exaggerated emotion

---

# Clothing / Accessories Requirements

All visible wearables should appear:
- Greek-inspired
- mythological
- ancient/classical

The system should avoid:
- modern clothing
- modern accessories
- modern jewelry
- contemporary fashion elements

Possible acceptable styles:
- armor
- robes
- Greek garments
- ceremonial shoulder pieces
- classical warrior aesthetics

---

# Composition Requirements

## Framing
Preferred composition:
- chest-up bust
- portrait-oriented framing
- centered subject

## Pose
The output does NOT need to preserve:
- exact head angle
- exact gaze direction
- exact orientation

The system may vary:
- head tilt
- gaze direction
- pose orientation

to improve visual quality and variety.

---

# Background Requirements

The output should maintain:
- dark cinematic background
- consistent visual tone
- atmospheric depth

Optional effects:
- floating ember particles
- warm glowing particles
- cinematic haze

Particle placement should vary per generation.

---

# Quality Requirements

## The output should:
- look coherent and intentional
- avoid AI artifacts
- avoid malformed anatomy
- avoid broken accessories
- avoid distorted helmets/clothing
- maintain clean silhouette

## The output should NOT:
- look glossy/plastic
- contain floating artifacts
- contain malformed eyes
- contain extra fingers/hands
- contain modern objects
- contain noisy texture hallucinations

---

# Runtime Expectations

Target experience:
- near real-time generation
- mobile-friendly latency
- scalable concurrent inference

The system should support:
- asynchronous generation
- status polling or realtime updates
- temporary image hosting

---

# Delivery Requirements

Generated images should:
- be downloadable
- be shareable
- support mobile browsers
- support in-app browsers

Generated assets are temporary and should not persist indefinitely.

---

# Safety / Moderation Expectations

The system should:
- validate uploaded selfies
- reject unsafe or invalid content
- avoid unsafe generations
- avoid offensive outputs

---

# Important Engineering Context

## This project is image-editing-centric

The system is NOT:
- pure text-to-image generation
- arbitrary character creation

The core task is:
- identity-preserving stylized transformation

---

# Critical Challenges

A successful pipeline must balance:
1. identity preservation
2. statue stylization
3. material consistency
4. accessory consistency
5. generation speed

Improving one dimension often hurts another.

---

# Known Failure Modes

Current/common failure cases include:
- identity drift
- glossy skin highlights
- liquid/smudged texture
- malformed Greek helmets
- inconsistent armor
- over-detailed hair
- modern-looking accessories
- broken facial geometry
- over-smooth outputs
- lighting inconsistency

---

# Desired System Flexibility

The pipeline should allow experimentation with:
- different foundation models
- LoRA finetuning
- multi-pass generation
- face swap workflows
- img2img pipelines
- reference-guided generation
- preprocessing/postprocessing stages
- editing-based workflows
- modular orchestration

The architecture should remain modular and model-agnostic.