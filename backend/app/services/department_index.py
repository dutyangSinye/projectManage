"""飞书部门树解析服务：统一路径、祖先补齐、后代筛选与选项输出。"""

from collections import defaultdict

from fastapi import HTTPException

from ..db.models import Department


class DepartmentIndex:
    """统一解析飞书部门树，并为筛选提供后代部门集合。"""

    def __init__(self, departments: list[Department]):
        self.departments = departments
        self.by_id = {item.id: item for item in departments}
        self.by_feishu_id = {item.feishu_department_id: item for item in departments}
        self.children_by_parent: dict[str | None, list[Department]] = defaultdict(list)
        for item in departments:
            self.children_by_parent[item.parent_feishu_department_id].append(item)

    def path(self, department_id: int | None) -> str:
        department = self.by_id.get(department_id) if department_id else None
        if not department:
            return "未分配部门"
        names: list[str] = []
        visited: set[str] = set()
        current = department
        while current:
            names.append(current.name)
            current_feishu_id = current.feishu_department_id
            if current_feishu_id in visited or not current.parent_feishu_department_id:
                break
            visited.add(current_feishu_id)
            parent = self.by_feishu_id.get(current.parent_feishu_department_id)
            if not parent:
                if current.parent_name and current.parent_name not in names:
                    names.append(current.parent_name)
                break
            current = parent
        return " / ".join(reversed(names))

    def root_name(self, department_id: int | None) -> str:
        path = self.path(department_id)
        return path.split(" / ", 1)[0] if path else "未分配部门"

    def descendants(self, department_id: int) -> set[int]:
        if department_id not in self.by_id:
            return set()
        result: set[int] = set()
        pending = [department_id]
        while pending:
            current_id = pending.pop()
            if current_id in result:
                continue
            result.add(current_id)
            current = self.by_id[current_id]
            pending.extend(child.id for child in self.children_by_parent.get(current.feishu_department_id, []))
        return result

    def with_ancestors(self, department_ids: set[int]) -> set[int]:
        """补齐已有数据部门的祖先，保证父部门也能作为筛选入口。"""
        result: set[int] = set()
        for department_id in department_ids:
            current = self.by_id.get(department_id)
            visited: set[str] = set()
            while current and current.id not in result:
                result.add(current.id)
                if not current.parent_feishu_department_id or current.feishu_department_id in visited:
                    break
                visited.add(current.feishu_department_id)
                current = self.by_feishu_id.get(current.parent_feishu_department_id)
        return result

    def resolve(self, department_id: int | None, department_name: str | None) -> int | None:
        if department_id is not None:
            if department_id not in self.by_id:
                raise HTTPException(400, "INVALID_DEPARTMENT")
            return department_id
        value = department_name.strip() if department_name and department_name.strip() else ""
        if not value:
            return None
        path_matches = [item.id for item in self.departments if self.path(item.id) == value]
        if len(path_matches) == 1:
            return path_matches[0]
        name_matches = [item.id for item in self.departments if item.name == value]
        if len(name_matches) == 1:
            return name_matches[0]
        raise HTTPException(400, "INVALID_DEPARTMENT")

    def options(self, department_ids: set[int] | None = None, active_only: bool = True) -> list[str]:
        values = [
            item
            for item in self.departments
            if (not active_only or item.is_active)
            and (department_ids is None or item.id in department_ids)
        ]
        return [self.path(item.id) for item in sorted(values, key=lambda current: (self.path(current.id), current.id))]
