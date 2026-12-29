from app.contracts.cv import Cv
from app.contracts.job import Job
from app.contracts.profile import Profile
from app.contracts.project import Project
from app.contracts.repository import Repository
from app.contracts.review import ProjectReview

SHARED_CONTRACTS = (Profile, Repository, Project, Job, ProjectReview, Cv)
