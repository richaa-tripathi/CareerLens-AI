"""
CareerLens AI - Semantic Resume Job Matching

Includes:
1. Exact skill matching
2. One-to-one semantic skill matching
3. Missing skill detection
4. Explainable match score
5. Exact matching fallback if semantic model fails
"""

from sentence_transformers import SentenceTransformer, util


# Load model only when required
_model = None

SIMILARITY_THRESHOLD = 0.70


def get_semantic_model():
    global _model

    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")

    return _model


def clean_skill_list(skills):
    """
    Remove empty and duplicate skills.
    Treat a single string as one skill.
    """

    if skills is None:
        return []

    if isinstance(skills, str):
        skills = [skills]

    cleaned = []
    seen = set()

    for skill in skills:
        if not skill:
            continue

        skill = str(skill).strip()

        if not skill:
            continue

        normalized = skill.lower()

        if normalized not in seen:
            cleaned.append(skill)
            seen.add(normalized)

    return cleaned


def match_skills(resume_skills, jd_skills):
    """
    Compare resume skills with job description skills
    using exact and one-to-one semantic matching.
    """

    resume_skills = clean_skill_list(resume_skills)
    jd_skills = clean_skill_list(jd_skills)

    if not jd_skills:
        return {
            "matching_skills": [],
            "missing_skills": [],
            "match_score": 0,
            "semantic_matches": []
        }

    # Normalize skills for exact comparison
    resume_map = {
        skill.lower(): skill
        for skill in resume_skills
    }

    jd_map = {
        skill.lower(): skill
        for skill in jd_skills
    }

    # Exact matching
    exact_matches = set(resume_map).intersection(
        jd_map
    )

    matching_skills = [
        resume_map[skill]
        for skill in sorted(exact_matches)
    ]

    matched_jd_skills = set(exact_matches)
    semantic_matches = []

    # Remove exact matches before semantic matching
    remaining_resume = [
        skill for skill in resume_skills
        if skill.lower() not in exact_matches
    ]

    remaining_jd = [
        skill for skill in jd_skills
        if skill.lower() not in exact_matches
    ]

    # Semantic matching
    if remaining_resume and remaining_jd:

        try:
            model = get_semantic_model()

            resume_embeddings = model.encode(
                remaining_resume,
                convert_to_tensor=True
            )

            jd_embeddings = model.encode(
                remaining_jd,
                convert_to_tensor=True
            )

            similarity_matrix = util.cos_sim(
                jd_embeddings,
                resume_embeddings
            )

            # Collect all candidate matches above threshold
            candidates = []

            for jd_index, jd_skill in enumerate(remaining_jd):

                for resume_index, resume_skill in enumerate(
                    remaining_resume
                ):

                    similarity_score = float(
                        similarity_matrix[jd_index][resume_index].item()
                    )

                    if similarity_score >= SIMILARITY_THRESHOLD:

                        candidates.append({
                            "jd_index": jd_index,
                            "resume_index": resume_index,
                            "jd_skill": jd_skill,
                            "resume_skill": resume_skill,
                            "similarity": similarity_score
                        })

            # Highest similarity matches are considered first.
            # Each resume skill and JD skill can be used only once.
            candidates.sort(
                key=lambda item: (
                    -item["similarity"],
                    item["jd_skill"].lower(),
                    item["resume_skill"].lower()
                )
            )

            used_jd = set()
            used_resume = set()

            for candidate in candidates:

                jd_index = candidate["jd_index"]
                resume_index = candidate["resume_index"]

                if jd_index in used_jd:
                    continue

                if resume_index in used_resume:
                    continue

                jd_skill = candidate["jd_skill"]
                resume_skill = candidate["resume_skill"]

                matching_skills.append(jd_skill)

                matched_jd_skills.add(jd_skill.lower())

                semantic_matches.append({
                    "resume_skill": resume_skill,
                    "required_skill": jd_skill,
                    "similarity": round(
                        candidate["similarity"] * 100,
                        2
                    )
                })

                used_jd.add(jd_index)
                used_resume.add(resume_index)

        except Exception as e:
            # Exact matching remains available if the model fails
            print(f"Semantic matching unavailable: {e}")

    # Find missing skills
    missing_skills = sorted([
        skill for skill in jd_skills
        if skill.lower() not in matched_jd_skills
    ])

    # Calculate match score
    total_required = len(jd_skills)
    total_matched = len(matched_jd_skills)

    match_score = (
        total_matched / total_required
    ) * 100 if total_required else 0

    return {
        "matching_skills": sorted(set(matching_skills)),
        "missing_skills": missing_skills,
        "match_score": round(match_score, 2),
        "semantic_matches": semantic_matches
    }


def explain_score(
    matching_skills,
    missing_skills,
    semantic_matches=None
):
    """
    Explain how the match score was calculated.
    """

    semantic_matches = semantic_matches or []

    matched = len(matching_skills)
    missing = len(missing_skills)
    total = matched + missing

    if total == 0:
        return "No required skills were found in the job description."

    semantic_count = len(semantic_matches)
    exact_count = matched - semantic_count

    return (
        f"The resume matches {matched} out of {total} "
        f"required skills. This includes {exact_count} exact "
        f"matches and {semantic_count} semantic matches. "
        f"{missing} skills are missing."
    )


def analyze_match(resume_skills, jd_skills):
    """
    Complete semantic resume-job skill analysis.
    """

    result = match_skills(
        resume_skills,
        jd_skills
    )

    explanation = explain_score(
        result["matching_skills"],
        result["missing_skills"],
        result["semantic_matches"]
    )

    result["score_explanation"] = explanation

    return result
