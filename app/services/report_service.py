from app.repositories.time_entry_repository import search_time_entries


def _add_minutes(target, key, minutes):
    target[key] = target.get(key, 0) + minutes


def get_report_summary(filters=None):
    entries = search_time_entries(filters or {})

    total_minutes = sum(entry.duration_minutes for entry in entries)
    total_blocks = sum(entry.duration_blocks for entry in entries)

    by_activity_type = {}
    by_project = {}
    by_category = {}
    by_subcategory = {}
    by_driver = {}

    for entry in entries:
        activity_key = entry.activity_type
        project_key = f"{entry.project.code} - {entry.project.name}"
        category_key = entry.category.name
        subcategory_key = entry.subcategory.name
        driver_key = f"{entry.driver.tag} - {entry.driver.name}"

        _add_minutes(by_activity_type, activity_key, entry.duration_minutes)
        _add_minutes(by_project, project_key, entry.duration_minutes)
        _add_minutes(by_category, category_key, entry.duration_minutes)
        _add_minutes(by_subcategory, subcategory_key, entry.duration_minutes)
        _add_minutes(by_driver, driver_key, entry.duration_minutes)

    return {
        "entries_count": len(entries),
        "total_minutes": total_minutes,
        "total_hours": round(total_minutes / 60, 2),
        "total_blocks": total_blocks,
        "by_activity_type": by_activity_type,
        "by_project": by_project,
        "by_category": by_category,
        "by_subcategory": by_subcategory,
        "by_driver": by_driver,
    }
