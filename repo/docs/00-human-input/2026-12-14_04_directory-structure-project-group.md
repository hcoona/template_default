# 2026-12-14 Directory Structure and Project Group

## 2026-12-14 Wave 1

We had a draft for directory structure in [this conversation log](2026-12-14_01_tla-to-csharp-workflow.json). However, I want to add a situation that is not covered in the original discussion.

We may need to add a abstract concept Project Group. A Project Group could represent a logical collection of related projects within the repository. However, it may span app & lab & apm directories, which may force us to rethink how we organize and reference projects across different parts of the repository.

I also noticed that the source projects are not 1:1 mapped to test projects. A single source project might have multiple corresponding test projects, for example, unit test, integration test, etc. A test project might also cover multiple source projects, for example, an end-to-end test project that validates interactions between several source projects.

Also a group of project may need a combined TLA+ specification to capture the interactions and dependencies between the projects within the group. And more, like requirements, acceptance criteria, and other documentation that spans multiple projects within the group.

## 2026-12-14 Wave 2

After a carefully consideration, we may need to think about whether it's worth to embed the project metadata into the directory structure itself. Since we decided to use apple/pkl for configuration management and file generation, it might be more flexible to keep the metadata separate from the directory structure, allowing us to manage and update it independently.
