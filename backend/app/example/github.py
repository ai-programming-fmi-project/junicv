from datetime import UTC, datetime

from app.contracts.project import ProjectRule
from app.contracts.proof import CodeLine
from app.contracts.repository import (
    Contributor,
    DependencyFile,
    FileInfo,
    Language,
    RepositoryFacts,
    RepositorySummary,
    RepositoryType,
    Technology,
)
from app.tables import ProjectRow, RepoFileRow, RepositoryRow

STUDENT = "example-student"
TEAM = "example-parcel-team"

PARCEL_API = "src/main/java/com/example/parcel"
PARCEL_MAIL = "src/main/java/com/example/mail"
LIBRARY = "src/main/java/com/example/library"
LIBRARY_TEST = "src/test/java/com/example/library"

STORED_CODE = {
    "parcel-api": {
        "README.md": """\
# parcel-api

The server of Parcel tracker, our team project for the software
engineering course. A shop registers a parcel, a courier changes its
status, and the recipient sees where it is.

## Services

- `parcel-api` stores the parcels and sends an event when one arrives
- `parcel-mail` listens to these events and writes to the recipient
- `parcel-web` is the page for shops and couriers

## Start

    mvn spring-boot:run
""",
        "pom.xml": """\
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>3.5.0</version>
  </parent>
  <groupId>com.example</groupId>
  <artifactId>parcel-api</artifactId>
  <version>1.0.0</version>
  <dependencies>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
    <dependency>
      <groupId>org.springframework.kafka</groupId>
      <artifactId>spring-kafka</artifactId>
    </dependency>
  </dependencies>
</project>
""",
        f"{PARCEL_API}/Parcel.java": """\
package com.example.parcel;

public record Parcel(String id, String recipientEmail, Status status) {

    public enum Status {
        REGISTERED,
        ON_THE_WAY,
        ARRIVED
    }

    public Parcel withStatus(Status newStatus) {
        return new Parcel(id, recipientEmail, newStatus);
    }
}
""",
        f"{PARCEL_API}/ParcelEvents.java": """\
package com.example.parcel;

import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

@Component
public class ParcelEvents {

    private static final String ARRIVED = "parcel-arrived";

    private final KafkaTemplate<String, String> kafka;

    public ParcelEvents(KafkaTemplate<String, String> kafka) {
        this.kafka = kafka;
    }

    public void sendArrived(Parcel parcel) {
        kafka.send(ARRIVED, parcel.id(), parcel.recipientEmail());
    }
}
""",
        f"{PARCEL_API}/ParcelService.java": """\
package com.example.parcel;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.stereotype.Service;

@Service
public class ParcelService {

    private final Map<String, Parcel> parcels = new ConcurrentHashMap<>();
    private final ParcelEvents events;

    public ParcelService(ParcelEvents events) {
        this.events = events;
    }

    public void register(String id, String recipientEmail) {
        parcels.put(id, new Parcel(id, recipientEmail, Parcel.Status.REGISTERED));
    }

    public Parcel changeStatus(String id, Parcel.Status next) {
        Parcel changed = parcels.compute(id, (key, parcel) -> {
            if (parcel == null || next.ordinal() != parcel.status().ordinal() + 1) {
                throw new IllegalArgumentException("Status " + next + " is not possible");
            }
            return parcel.withStatus(next);
        });
        if (next == Parcel.Status.ARRIVED) {
            events.sendArrived(changed);
        }
        return changed;
    }
}
""",
    },
    "parcel-mail": {
        "README.md": """\
# parcel-mail

Part of Parcel tracker. Sends an e-mail to the recipient when a parcel
has arrived.

It does not know the server. It only listens to the topic
`parcel-arrived`, so the server keeps working when no e-mails can be
sent.

## Start

    mvn spring-boot:run
""",
        "pom.xml": """\
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>3.5.0</version>
  </parent>
  <groupId>com.example</groupId>
  <artifactId>parcel-mail</artifactId>
  <version>1.0.0</version>
  <dependencies>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-mail</artifactId>
    </dependency>
    <dependency>
      <groupId>org.springframework.kafka</groupId>
      <artifactId>spring-kafka</artifactId>
    </dependency>
  </dependencies>
</project>
""",
        f"{PARCEL_MAIL}/ArrivalListener.java": """\
package com.example.mail;

import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.mail.SimpleMailMessage;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.stereotype.Component;

@Component
public class ArrivalListener {

    private final JavaMailSender mailSender;

    public ArrivalListener(JavaMailSender mailSender) {
        this.mailSender = mailSender;
    }

    @KafkaListener(topics = "parcel-arrived", groupId = "parcel-mail")
    public void onArrival(ConsumerRecord<String, String> event) {
        SimpleMailMessage message = new SimpleMailMessage();
        message.setTo(event.value());
        message.setSubject("Your parcel has arrived");
        message.setText("Parcel " + event.key() + " is waiting for you.");
        mailSender.send(message);
    }
}
""",
    },
    "parcel-web": {
        "README.md": """\
# parcel-web

Part of Parcel tracker. The page where shops register parcels and
couriers change their status.

It needs a running `parcel-api`.

## Start

    npm install
    npm run dev
""",
        "package.json": """\
{
  "name": "parcel-web",
  "private": true,
  "scripts": {
    "dev": "vite"
  },
  "dependencies": {
    "react": "19.1.0",
    "react-dom": "19.1.0"
  },
  "devDependencies": {
    "typescript": "5.8.3",
    "vite": "6.3.5"
  }
}
""",
        "src/ParcelList.tsx": """\
import { useEffect, useState } from "react";
import { StatusBadge, type Status } from "./StatusBadge";

type Parcel = { id: string; status: Status };

export function ParcelList() {
  const [parcels, setParcels] = useState<Parcel[]>([]);

  useEffect(() => {
    fetch("/api/parcels")
      .then((response) => response.json())
      .then(setParcels);
  }, []);

  return (
    <ul>
      {parcels.map((parcel) => (
        <li key={parcel.id}>
          {parcel.id} <StatusBadge status={parcel.status} />
        </li>
      ))}
    </ul>
  );
}
""",
        "src/StatusBadge.tsx": """\
export type Status = "REGISTERED" | "ON_THE_WAY" | "ARRIVED";

const LABELS: Record<Status, string> = {
  REGISTERED: "Registered",
  ON_THE_WAY: "On the way",
  ARRIVED: "Arrived",
};

export function StatusBadge({ status }: { status: Status }) {
  return <span className={`badge ${status}`}>{LABELS[status]}</span>;
}
""",
    },
    "library-api": {
        "README.md": """\
# library-api

A REST service for a small library. It stores books, members and loans
in PostgreSQL.

## Rules

- A book can be lent to only one member at a time
- A member can have at most three books

## Start

    mvn spring-boot:run

## Tests

    mvn test
""",
        "pom.xml": """\
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>3.5.0</version>
  </parent>
  <groupId>com.example</groupId>
  <artifactId>library-api</artifactId>
  <version>1.0.0</version>
  <dependencies>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-data-jpa</artifactId>
    </dependency>
    <dependency>
      <groupId>org.postgresql</groupId>
      <artifactId>postgresql</artifactId>
    </dependency>
    <dependency>
      <groupId>org.junit.jupiter</groupId>
      <artifactId>junit-jupiter</artifactId>
      <scope>test</scope>
    </dependency>
  </dependencies>
</project>
""",
        "src/main/resources/schema.sql": """\
CREATE TABLE book (
    id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL
);

CREATE TABLE member (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE loan (
    id BIGSERIAL PRIMARY KEY,
    book_id BIGINT NOT NULL REFERENCES book (id),
    member_id BIGINT NOT NULL REFERENCES member (id),
    returned BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE UNIQUE INDEX one_open_loan_per_book ON loan (book_id) WHERE NOT returned;
""",
        f"{LIBRARY}/LoanController.java": """\
package com.example.library;

import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class LoanController {

    private final LoanRepository loans;

    public LoanController(LoanRepository loans) {
        this.loans = loans;
    }

    @GetMapping("/members/{memberId}/loans")
    public List<Loan> openLoans(@PathVariable long memberId) {
        return loans.findByMemberIdAndReturnedFalse(memberId);
    }

    @PostMapping("/members/{memberId}/loans")
    public Loan lend(@PathVariable long memberId, @RequestParam long bookId) {
        LoanRules.check(openLoans(memberId).size(), loans.existsByBookIdAndReturnedFalse(bookId));
        return loans.save(new Loan(bookId, memberId));
    }
}
""",
        f"{LIBRARY}/LoanRepository.java": """\
package com.example.library;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface LoanRepository extends JpaRepository<Loan, Long> {

    List<Loan> findByMemberIdAndReturnedFalse(long memberId);

    boolean existsByBookIdAndReturnedFalse(long bookId);
}
""",
        f"{LIBRARY}/Loan.java": """\
package com.example.library;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;

@Entity
public class Loan {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private long bookId;
    private long memberId;
    private boolean returned;

    protected Loan() {
    }

    public Loan(long bookId, long memberId) {
        this.bookId = bookId;
        this.memberId = memberId;
    }

    public Long getId() {
        return id;
    }

    public long getBookId() {
        return bookId;
    }
}
""",
        f"{LIBRARY}/LoanRules.java": """\
package com.example.library;

public final class LoanRules {

    static final int MAX_OPEN_LOANS = 3;

    private LoanRules() {
    }

    static void check(int openLoans, boolean bookIsLent) {
        if (bookIsLent) {
            throw new IllegalStateException("The book is already lent");
        }
        if (openLoans >= MAX_OPEN_LOANS) {
            throw new IllegalStateException("A member can have at most three books");
        }
    }
}
""",
        f"{LIBRARY_TEST}/LoanRulesTest.java": """\
package com.example.library;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;

class LoanRulesTest {

    @Test
    void lentBookCannotBeLentAgain() {
        assertThrows(IllegalStateException.class, () -> LoanRules.check(0, true));
    }

    @Test
    void fourthBookIsRefused() {
        assertDoesNotThrow(() -> LoanRules.check(2, false));
        assertThrows(IllegalStateException.class, () -> LoanRules.check(3, false));
    }
}
""",
    },
    "weather-box": {
        "README.md": """\
# weather-box

A small weather station in a wooden box. It measures temperature and
humidity every minute and shows them on a display.

First prize at the school fair 2024.

## Parts

- ESP32 board
- DHT22 sensor
- OLED display, 128 x 64

## Copy to the board

    pip install -r requirements.txt
    mpremote cp main.py :main.py
""",
        "requirements.txt": """\
mpremote==1.23.0
""",
        "main.py": """\
import time

import dht
import ssd1306
from machine import I2C, Pin

SECONDS_BETWEEN_READINGS = 60

sensor = dht.DHT22(Pin(4))
display = ssd1306.SSD1306_I2C(128, 64, I2C(0, scl=Pin(22), sda=Pin(21)))


def show(lines):
    display.fill(0)
    for number, line in enumerate(lines):
        display.text(line, 0, number * 16)
    display.show()


while True:
    try:
        sensor.measure()
        show([f"{sensor.temperature():.1f} C", f"{sensor.humidity():.0f} %"])
    except OSError:
        show(["Sensor error"])
    time.sleep(SECONDS_BETWEEN_READINGS)
""",
    },
}

HOMEWORK_FILES = {
    "README.md": """\
# oop-homework

Homework for the OOP course. One folder per week.
""",
    "week1/Rectangle.java": """\
public record Rectangle(double width, double height) {
    public double area() {
        return width * height;
    }
}
""",
    "week2/Counter.java": """\
public class Counter {
    private int value;

    public void increase() {
        value++;
    }

    public int value() {
        return value;
    }
}
""",
}

DEPENDENCY_FILES = ("pom.xml", "package.json", "requirements.txt")


def example_projects(profile_id: int) -> list[ProjectRow]:
    return [
        ProjectRow(
            profile_id=profile_id,
            name="Parcel tracker",
            sentence="A system that follows parcels from the shop to the recipient.",
            suggested=True,
            rule=ProjectRule.anything_else,
            reason="63 of 138 commits are yours.",
            role="Mostly the server (parcel-api) and the e-mails (parcel-mail)",
        ),
        ProjectRow(
            profile_id=profile_id,
            name="Library API",
            sentence="A REST service that manages the books, members and loans of a library.",
            form_project_id="project-1",
            suggested=True,
            rule=ProjectRule.anything_else,
            reason="34 of 34 commits are yours.",
            role="Built alone",
        ),
        ProjectRow(
            profile_id=profile_id,
            name="Weather station",
            sentence="A device that measures temperature and humidity and shows them on a display.",
            suggested=True,
            rule=ProjectRule.anything_else,
            reason="26 of 26 commits are yours.",
            role="Built alone",
            achievement="First prize at the school fair",
        ),
        ProjectRow(
            profile_id=profile_id,
            name="Homework",
            sentence="Solutions to the weekly tasks of a course on object-oriented programming.",
            suggested=False,
            rule=ProjectRule.no_product,
            reason="Exercises: 'Homework for the OOP course'",
            role="Built alone",
        ),
        ProjectRow(
            profile_id=profile_id,
            name="Event planner",
            sentence="A website where members of a student club sign up for events.",
            form_project_id="project-2",
            suggested=True,
            rule=ProjectRule.only_in_cv,
            reason="From your CV, no repository.",
            included=True,
        ),
    ]


def example_repositories(profile_id: int, project_ids: dict[str, int]) -> list[RepositoryRow]:
    return [
        RepositoryRow(
            profile_id=profile_id,
            project_id=project_ids["Parcel tracker"],
            github_id=1,
            owner=TEAM,
            name="parcel-api",
            private=False,
            last_commit="a1" * 20,
            facts=example_facts(
                TEAM,
                "parcel-api",
                STORED_CODE["parcel-api"],
                {"Java": ".java"},
                description="Server of Parcel tracker",
                topics=("java", "kafka"),
                first_commit_at=datetime(2026, 2, 20, 14, 5, tzinfo=UTC),
                last_commit_at=datetime(2026, 5, 28, 18, 40, tzinfo=UTC),
                contributors=team_commits(41, 20, 9),
                own_files=(
                    "README.md",
                    "pom.xml",
                    f"{PARCEL_API}/ParcelEvents.java",
                    f"{PARCEL_API}/ParcelService.java",
                ),
            ),
            summary=RepositorySummary(
                type=RepositoryType.product,
                quote="The server of Parcel tracker",
                sentence="The server that stores parcels and announces their arrival.",
                technologies=(
                    Technology(name="Java", found_in=".java"),
                    Technology(name="Spring Boot", found_in="spring-boot-starter-web"),
                    Technology(name="Kafka", found_in="spring-kafka"),
                ),
            ),
        ),
        RepositoryRow(
            profile_id=profile_id,
            project_id=project_ids["Parcel tracker"],
            github_id=2,
            owner=TEAM,
            name="parcel-mail",
            private=False,
            last_commit="b2" * 20,
            facts=example_facts(
                TEAM,
                "parcel-mail",
                STORED_CODE["parcel-mail"],
                {"Java": ".java"},
                description="E-mails of Parcel tracker",
                first_commit_at=datetime(2026, 3, 16, 9, 30, tzinfo=UTC),
                last_commit_at=datetime(2026, 5, 27, 20, 15, tzinfo=UTC),
                contributors=team_commits(18, 4, 1),
                own_files=("README.md", "pom.xml", f"{PARCEL_MAIL}/ArrivalListener.java"),
            ),
            summary=RepositorySummary(
                type=RepositoryType.product,
                quote="Sends an e-mail to the recipient",
                sentence="A service that writes to the recipient when a parcel has arrived.",
                technologies=(
                    Technology(name="Java", found_in=".java"),
                    Technology(name="Spring Boot", found_in="spring-boot-starter-mail"),
                    Technology(name="Kafka", found_in="spring-kafka"),
                ),
            ),
        ),
        RepositoryRow(
            profile_id=profile_id,
            project_id=project_ids["Parcel tracker"],
            github_id=3,
            owner=TEAM,
            name="parcel-web",
            private=False,
            last_commit="c3" * 20,
            facts=example_facts(
                TEAM,
                "parcel-web",
                STORED_CODE["parcel-web"],
                {"TypeScript": ".tsx"},
                description="Page of Parcel tracker",
                first_commit_at=datetime(2026, 3, 2, 11, 0, tzinfo=UTC),
                last_commit_at=datetime(2026, 5, 29, 12, 25, tzinfo=UTC),
                contributors=team_commits(4, 3, 38),
                own_files=("src/StatusBadge.tsx",),
            ),
            summary=RepositorySummary(
                type=RepositoryType.product,
                quote="The page where shops register parcels",
                sentence="The page for shops and couriers.",
                technologies=(
                    Technology(name="TypeScript", found_in="typescript"),
                    Technology(name="React", found_in="react"),
                ),
            ),
        ),
        RepositoryRow(
            profile_id=profile_id,
            project_id=project_ids["Library API"],
            github_id=4,
            owner=STUDENT,
            name="library-api",
            private=False,
            last_commit="d4" * 20,
            facts=example_facts(
                STUDENT,
                "library-api",
                STORED_CODE["library-api"],
                {"Java": ".java"},
                description="REST service for a small library",
                topics=("java", "postgresql"),
                first_commit_at=datetime(2025, 10, 11, 16, 0, tzinfo=UTC),
                last_commit_at=datetime(2026, 1, 18, 21, 10, tzinfo=UTC),
                contributors=(Contributor(login=STUDENT, commits=34),),
            ),
            summary=RepositorySummary(
                type=RepositoryType.product,
                quote="A REST service for a small library",
                sentence="A REST service that manages the books, members and loans of a library.",
                technologies=(
                    Technology(name="Java", found_in=".java"),
                    Technology(name="Spring Boot", found_in="spring-boot-starter-web"),
                    Technology(name="Spring Data JPA", found_in="spring-boot-starter-data-jpa"),
                    Technology(name="PostgreSQL", found_in="postgresql"),
                    Technology(name="JUnit", found_in="junit-jupiter"),
                ),
            ),
        ),
        RepositoryRow(
            profile_id=profile_id,
            project_id=project_ids["Weather station"],
            github_id=5,
            owner=STUDENT,
            name="weather-box",
            private=False,
            last_commit="e5" * 20,
            facts=example_facts(
                STUDENT,
                "weather-box",
                STORED_CODE["weather-box"],
                {"Python": ".py"},
                first_commit_at=datetime(2024, 1, 13, 10, 0, tzinfo=UTC),
                last_commit_at=datetime(2024, 4, 21, 17, 45, tzinfo=UTC),
                contributors=(Contributor(login=STUDENT, commits=26),),
            ),
            summary=RepositorySummary(
                type=RepositoryType.product,
                quote="A small weather station in a wooden box",
                sentence=(
                    "A device that measures temperature and humidity and shows them on a display."
                ),
                technologies=(
                    Technology(name="Python", found_in=".py"),
                    Technology(name="MicroPython", found_in="mpremote"),
                ),
                achievement="First prize at the school fair",
            ),
        ),
        RepositoryRow(
            profile_id=profile_id,
            project_id=project_ids["Homework"],
            github_id=6,
            owner=STUDENT,
            name="oop-homework",
            private=False,
            last_commit="f6" * 20,
            facts=example_facts(
                STUDENT,
                "oop-homework",
                HOMEWORK_FILES,
                {"Java": ".java"},
                first_commit_at=datetime(2025, 2, 25, 19, 0, tzinfo=UTC),
                last_commit_at=datetime(2025, 6, 3, 22, 30, tzinfo=UTC),
                contributors=(Contributor(login=STUDENT, commits=15),),
            ),
            summary=RepositorySummary(
                type=RepositoryType.exercises,
                quote="Homework for the OOP course",
                sentence=(
                    "Solutions to the weekly tasks of a course on object-oriented programming."
                ),
                technologies=(Technology(name="Java", found_in=".java"),),
            ),
        ),
    ]


def example_facts(
    owner: str, name: str, files: dict[str, str], languages: dict[str, str], **other
) -> RepositoryFacts:
    sizes = {path: len(text.encode()) for path, text in files.items()}
    return RepositoryFacts(
        url=f"https://example.com/{owner}/{name}",
        default_branch="main",
        read_branch="main",
        readme=files["README.md"],
        languages=tuple(
            Language(
                name=language,
                bytes=sum(size for path, size in sizes.items() if path.endswith(ending)),
            )
            for language, ending in languages.items()
        ),
        dependency_files=tuple(
            DependencyFile(path=path, text=files[path])
            for path in DEPENDENCY_FILES
            if path in files
        ),
        files=tuple(FileInfo(path=path, size=size) for path, size in sizes.items()),
        **other,
    )


def team_commits(
    student: int, first_teammate: int, second_teammate: int
) -> tuple[Contributor, ...]:
    return (
        Contributor(login=STUDENT, commits=student),
        Contributor(login="example-teammate-1", commits=first_teammate),
        Contributor(login="example-teammate-2", commits=second_teammate),
    )


def example_repo_files(repositories: list[RepositoryRow]) -> list[RepoFileRow]:
    return [
        RepoFileRow(
            repository_id=repository.id, commit=repository.last_commit, path=path, text=text
        )
        for repository in repositories
        for path, text in STORED_CODE.get(repository.name, {}).items()
    ]


def code_line(
    repository_ids: dict[str, int], repository: str, path: str, quote: str
) -> CodeLine:
    lines = STORED_CODE[repository][path].splitlines()
    number = next(number for number, line in enumerate(lines, start=1) if quote in line)
    return CodeLine(repository_id=repository_ids[repository], path=path, line=number, quote=quote)
