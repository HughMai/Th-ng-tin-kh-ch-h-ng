# ClickUp API v2 Reference

Base URL: `https://api.clickup.com/api/v2`

Auth: All requests require `Authorization: {api_key}` header (no "Bearer" prefix).

---

## User

| Method | Path | Description |
|--------|------|-------------|
| GET | `/user` | Get authenticated user details |

---

## Teams / Workspaces

| Method | Path | Description |
|--------|------|-------------|
| GET | `/team` | List all authorized workspaces |
| GET | `/team/{team_id}/member` | List members of a workspace |

---

## Spaces

| Method | Path | Description |
|--------|------|-------------|
| GET | `/team/{team_id}/space` | List spaces in a workspace (`?archived=false`) |
| GET | `/space/{space_id}` | Get space details |
| POST | `/team/{team_id}/space` | Create space (`name`, `multiple_assignees`, `features`) |
| PUT | `/space/{space_id}` | Update space (name, color, privacy, features) |
| DELETE | `/space/{space_id}` | Delete space |

---

## Folders

| Method | Path | Description |
|--------|------|-------------|
| GET | `/space/{space_id}/folder` | List folders in a space (`?archived=false`) |
| GET | `/folder/{folder_id}` | Get folder details |
| POST | `/space/{space_id}/folder` | Create folder (`name`) |
| PUT | `/folder/{folder_id}` | Update folder (`name`) |
| DELETE | `/folder/{folder_id}` | Delete folder |

---

## Lists

| Method | Path | Description |
|--------|------|-------------|
| GET | `/folder/{folder_id}/list` | List lists in a folder (`?archived=false`) |
| GET | `/space/{space_id}/list` | List folderless lists in a space |
| GET | `/list/{list_id}` | Get list details |
| POST | `/folder/{folder_id}/list` | Create list in folder (`name`, `content`, `due_date`, `priority`, `assignee`, `status`) |
| POST | `/space/{space_id}/list` | Create folderless list |
| PUT | `/list/{list_id}` | Update list (name, content, due dates, priority, assignee, color, status) |
| DELETE | `/list/{list_id}` | Delete list |

---

## Tasks

| Method | Path | Description |
|--------|------|-------------|
| GET | `/list/{list_id}/task` | Get tasks in a list (100/page, paginated) |
| GET | `/task/{task_id}` | Get task details |
| GET | `/team/{team_id}/task` | Get filtered tasks across workspace |
| POST | `/list/{list_id}/task` | Create task |
| PUT | `/task/{task_id}` | Update task |
| DELETE | `/task/{task_id}` | Delete task |

**Create/Update task body fields:** `name`, `description`, `markdown_description`, `assignees`, `tags`, `status`, `priority` (1=urgent, 2=high, 3=normal, 4=low), `due_date` (unix ms), `start_date` (unix ms), `parent` (subtask), `custom_fields`

**Get tasks query params:** `page`, `order_by`, `reverse`, `subtasks`, `statuses[]`, `include_closed`, `assignees[]`, `tags[]`, `due_date_gt`, `due_date_lt`, `date_created_gt`, `date_created_lt`, `date_updated_gt`, `date_updated_lt`, `custom_fields`

---

## Custom Fields

| Method | Path | Description |
|--------|------|-------------|
| GET | `/list/{list_id}/field` | Get custom fields for a list |
| POST | `/task/{task_id}/field/{field_id}` | Set custom field value on a task |
| DELETE | `/task/{task_id}/field/{field_id}` | Remove custom field value from task |

---

## Comments

| Method | Path | Description |
|--------|------|-------------|
| GET | `/task/{task_id}/comment` | Get task comments (25 most recent, paginated) |
| POST | `/task/{task_id}/comment` | Create task comment (`comment_text`, `assignee`, `notify_all`) |
| POST | `/list/{list_id}/comment` | Create list comment |
| POST | `/view/{view_id}/comment` | Create view comment |
| PUT | `/comment/{comment_id}` | Update comment (content, assignee, resolved status) |
| DELETE | `/comment/{comment_id}` | Delete comment |

---

## Checklists

| Method | Path | Description |
|--------|------|-------------|
| POST | `/task/{task_id}/checklist` | Create checklist (`name`) |
| PUT | `/checklist/{checklist_id}` | Update checklist (name, position) |
| DELETE | `/checklist/{checklist_id}` | Delete checklist |
| POST | `/checklist/{checklist_id}/checklist_item` | Add checklist item (`name`, `assignee`) |
| PUT | `/checklist/{checklist_id}/checklist_item/{item_id}` | Update item (name, assignee, resolved, parent) |
| DELETE | `/checklist/{checklist_id}/checklist_item/{item_id}` | Delete checklist item |

---

## Members

| Method | Path | Description |
|--------|------|-------------|
| GET | `/list/{list_id}/member` | Get members with access to a list |
| GET | `/task/{task_id}/member` | Get members with access to a task |

---

## Tags

| Method | Path | Description |
|--------|------|-------------|
| GET | `/space/{space_id}/tag` | Get space tags |
| POST | `/space/{space_id}/tag` | Create tag (`tag.name`, `tag.tag_fg`, `tag.tag_bg`) |
| PUT | `/space/{space_id}/tag/{tag_name}` | Update tag |
| DELETE | `/space/{space_id}/tag/{tag_name}` | Delete tag |
| POST | `/task/{task_id}/tag/{tag_name}` | Add tag to task |
| DELETE | `/task/{task_id}/tag/{tag_name}` | Remove tag from task |

---

## Time Tracking

| Method | Path | Description |
|--------|------|-------------|
| GET | `/team/{team_id}/time_entries` | Get time entries (supports date range, assignees, tasks) |
| GET | `/team/{team_id}/time_entries/{timer_id}` | Get single time entry |
| POST | `/team/{team_id}/time_entries` | Create time entry (`tid` task id, `start`, `duration` in ms) |
| PUT | `/team/{team_id}/time_entries/{timer_id}` | Update time entry |
| DELETE | `/team/{team_id}/time_entries/{timer_id}` | Delete time entry |
| GET | `/team/{team_id}/time_entries/current` | Get running timer |
| POST | `/team/{team_id}/time_entries/start` | Start timer on task |
| POST | `/team/{team_id}/time_entries/stop` | Stop running timer |

---

## Goals

| Method | Path | Description |
|--------|------|-------------|
| GET | `/team/{team_id}/goal` | List workspace goals (`?include_completed=true`) |
| GET | `/goal/{goal_id}` | Get goal details and targets |
| POST | `/team/{team_id}/goal` | Create goal (`name`, `due_date`, `description`, `owners`, `color`) |
| PUT | `/goal/{goal_id}` | Update goal |
| DELETE | `/goal/{goal_id}` | Delete goal |
| POST | `/goal/{goal_id}/key_result` | Add target/key result to goal |
| PUT | `/key_result/{key_result_id}` | Update target |
| DELETE | `/key_result/{key_result_id}` | Delete target |

---

## Webhooks

| Method | Path | Description |
|--------|------|-------------|
| GET | `/team/{team_id}/webhook` | List workspace webhooks |
| POST | `/team/{team_id}/webhook` | Create webhook (`endpoint`, `events[]`, optional `space_id`/`folder_id`/`list_id`/`task_id`) |
| PUT | `/webhook/{webhook_id}` | Update webhook (endpoint, events, status) |
| DELETE | `/webhook/{webhook_id}` | Delete webhook |

**Common webhook events:** `taskCreated`, `taskUpdated`, `taskDeleted`, `taskCommentPosted`, `taskStatusUpdated`, `taskAssigneeUpdated`, `taskDueDateUpdated`, `listCreated`, `folderCreated`, `spaceCreated`

---

## Views

| Method | Path | Description |
|--------|------|-------------|
| GET | `/team/{team_id}/view` | Get workspace-level views |
| GET | `/space/{space_id}/view` | Get space views |
| GET | `/folder/{folder_id}/view` | Get folder views |
| GET | `/list/{list_id}/view` | Get list views |
| GET | `/view/{view_id}` | Get view details |
| GET | `/view/{view_id}/task` | Get tasks in a view |

---

## Task Templates

| Method | Path | Description |
|--------|------|-------------|
| GET | `/team/{team_id}/taskTemplate` | List task templates (`?page=0`) |
| POST | `/list/{list_id}/taskTemplate/{template_id}` | Create task from template |

---

## Shared Hierarchy

| Method | Path | Description |
|--------|------|-------------|
| GET | `/team/{team_id}/shared` | Get tasks/lists/folders shared with authenticated user |

---

## Notes

- **Custom task IDs:** Add `?custom_task_ids=true&team_id={team_id}` to use custom IDs instead of ClickUp IDs.
- **Pagination:** Tasks use `?page=0` (0-indexed). Each page returns up to 100 tasks.
- **Dates:** All timestamps are Unix milliseconds.
- **Priority:** 1=Urgent, 2=High, 3=Normal, 4=Low. `null` = no priority.
- **Rate limits:** 100 req/min on free, higher on paid plans. Check `X-RateLimit-*` response headers.
