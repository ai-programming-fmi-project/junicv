from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.example.cv import example_cv
from app.example.github import example_projects, example_repo_files, example_repositories
from app.example.job import example_ai_tasks, example_job, example_reviews
from app.example.profile import EXAMPLE_GITHUB_ID, example_profile
from app.tables import ProfileRow


def load_example(session: Session) -> ProfileRow:
    session.execute(delete(ProfileRow).where(ProfileRow.github_id == EXAMPLE_GITHUB_ID))

    profile = example_profile()
    session.add(profile)
    session.flush()

    projects = example_projects(profile.id)
    session.add_all(projects)
    session.flush()
    project_ids = {project.name: project.id for project in projects}

    repositories = example_repositories(profile.id, project_ids)
    session.add_all(repositories)
    session.flush()
    session.add_all(example_repo_files(repositories))
    repository_ids = {repository.name: repository.id for repository in repositories}

    job = example_job(profile.id, repository_ids)
    session.add(job)
    session.flush()

    session.add_all(example_reviews(job.id, project_ids, repository_ids))
    session.add(example_cv(job.id, project_ids, repository_ids))
    session.add_all(example_ai_tasks(profile.id, job.id, project_ids))
    session.flush()
    return profile


if __name__ == "__main__":
    with SessionLocal.begin() as session:
        load_example(session)
    print("Loaded the example profile.")
