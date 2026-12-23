# Week 1 Progress

## Completed

- Installed Docker and Docker Compose on CachyOS.
- Pulled the PostgreSQL Docker image.
- Added a Compose service and persistent data volume.
- Fixed the port mapping and PostgreSQL 18 volume mount path.
- Started the PostgreSQL container and confirmed it is running.

PostgreSQL is ready for Django to connect at `localhost:5432`.

- Models Created
    - User
    - Restaurant -- Applied index for faster search (active restaurants in city)
    - OpeningHours -- linked with Restaurant opening and closing
**Applied constraints on database fields**


