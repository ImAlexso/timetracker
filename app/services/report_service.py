from app.models import TimeEntry


def get_report_summary():
    entries = TimeEntry.query.all()

    total_minutes = sum(entry.duration_minutes for entry in entries)
    total_blocks = sum(entry.duration_blocks for entry in entries)

    by_project = {}
    by_category = {}
    by_subcategory = {}
    by_driver = {}

    for entry in entries:
        project_key = f"{entry.project.code} - {entry.project.name}"
        category_key = entry.category.name
        subcategory_key = entry.subcategory.name
        driver_key = f"{entry.driver.tag} - {entry.driver.name}"

        by_project[project_key] = by_project.get(project_key, 0) + entry.duration_minutes
        by_category[category_key] = by_category.get(category_key, 0) + entry.duration_minutes
        by_subcategory[subcategory_key] = by_subcategory.get(subcategory_key, 0) + entry.duration_minutes
        by_driver[driver_key] = by_driver.get(driver_key, 0) + entry.duration_minutes

    return {
        "total_minutes": total_minutes,
        "total_hours": round(total_minutes / 60, 2),
        "total_blocks": total_blocks,
        "by_project": by_project,
        "by_category": by_category,
        "by_subcategory": by_subcategory,
        "by_driver": by_driver,
    }
