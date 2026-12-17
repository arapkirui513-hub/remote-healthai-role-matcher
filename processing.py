import pandas as pd

from config import TOP_PRIORITY_LIMIT
from freshness import calculate_posting_age_days, get_apply_urgency, get_freshness_status
from scoring import classify_role, create_ai_summary, get_fit_status, keyword_match_score


def process_jobs(raw_jobs):
    processed_jobs = []

    for job in raw_jobs:
        title = job.get("title", "")
        company = job.get("company", "")
        source = job.get("source", "")
        location = job.get("location", "")
        description = job.get("description", "")
        posted_date = job.get("posted_date", "")
        url = job.get("url", "")

        combined_text = f"{title} {company} {location} {description}"

        fit_score = keyword_match_score(combined_text)
        role_category = classify_role(title, description)
        fit_status = get_fit_status(fit_score)

        posting_age_days = calculate_posting_age_days(posted_date)
        freshness_status = get_freshness_status(posting_age_days)
        apply_urgency = get_apply_urgency(posting_age_days)

        ai_summary = create_ai_summary(
            title=title,
            company=company,
            role_category=role_category,
            fit_score=fit_score,
            description=description,
        )

        processed_jobs.append({
            "title": title,
            "company": company,
            "source": source,
            "location": location,
            "role_category": role_category,
            "fit_score": fit_score,
            "fit_status": fit_status,
            "ai_summary": ai_summary,
            "posted_date": posted_date,
            "posting_age_days": posting_age_days,
            "freshness_status": freshness_status,
            "apply_urgency": apply_urgency,
            "url": url,
            "description": description,
        })

    return processed_jobs


def save_outputs(scored_jobs):
    df = pd.DataFrame(scored_jobs)

    if df.empty:
        print("No jobs found.")
        return

    df = df.sort_values(
        by=["fit_score", "posting_age_days"],
        ascending=[False, True],
        na_position="last",
    )

    df.to_csv("remote_jobs_multisource_scored.csv", index=False)
    print(f"Saved {len(df)} scored jobs to remote_jobs_multisource_scored.csv")

    shortlist_df = df[df["fit_score"] >= 40]
    shortlist_df.to_csv("remote_jobs_multisource_shortlist.csv", index=False)
    print(f"Saved {len(shortlist_df)} shortlisted jobs to remote_jobs_multisource_shortlist.csv")

    application_ready_df = df[
        (df["fit_score"] >= 60) &
        (df["apply_urgency"].isin(["apply today", "apply this week", "review manually"]))
    ]

    application_ready_df.to_csv("remote_jobs_apply_today.csv", index=False)
    print(f"Saved {len(application_ready_df)} application-ready jobs to remote_jobs_apply_today.csv")

    urgency_rank = {
        "apply today": 4,
        "apply this week": 3,
        "review manually": 2,
        "apply soon": 1,
        "low priority": 0,
    }

    top_priority_df = application_ready_df.copy()
    top_priority_df["urgency_rank"] = top_priority_df["apply_urgency"].map(urgency_rank)

    top_priority_df = top_priority_df.sort_values(
        by=["urgency_rank", "fit_score"],
        ascending=[False, False],
    ).drop(columns=["urgency_rank"]).head(TOP_PRIORITY_LIMIT)

    top_priority_df.to_csv("remote_jobs_top_priority.csv", index=False)
    print(f"Saved {len(top_priority_df)} top-priority jobs to remote_jobs_top_priority.csv")

    source_counts = df["source"].value_counts().reset_index()
    source_counts.columns = ["source", "job_count"]
    source_counts.to_csv("source_count_summary.csv", index=False)
    print("Saved source counts to source_count_summary.csv")

    company_counts = df["company"].value_counts().reset_index()
    company_counts.columns = ["company", "job_count"]
    company_counts.to_csv("company_intelligence_summary.csv", index=False)
    print("Saved company intelligence summary to company_intelligence_summary.csv")
