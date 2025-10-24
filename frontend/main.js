const { createApp } = Vue;

createApp({
  data() {
    return {
      devUserId: "",
      me: null,
      emps: [],
      form: {
        id: null,
        name: "",
        edu: "",
        level: "",
        titles: "",
        extra_points: 0,
        wecom_user_id: "",
        is_admin: false
      },
      editMode: false,
      searchText: ""
    };
  },
  computed: {
    filteredEmps() {
      if (!this.searchText) return this.emps;
      const q = this.searchText.toLowerCase();
      return this.emps.filter(e =>
        (e.name && e.name.toLowerCase().includes(q)) ||
        (e.wecom_user_id && e.wecom_user_id.toLowerCase().includes(q))
      );
    }
  },
  methods: {
    async loadMyInfo() {
      if (!this.devUserId) return alert("请输入 user_id");
      try {
        const res = await fetch(`/api/employee/me?user_id=${encodeURIComponent(this.devUserId)}`);
        if (!res.ok) {
          const t = await res.json();
          throw new Error(t.error || "error");
        }
        this.me = await res.json();
        if (this.me.is_admin) {
          await this.loadList();
        } else {
          this.emps = [];
        }
      } catch (e) {
        alert("获取用户信息失败: " + (e.message || e));
        this.me = null;
      }
    },

    async loadList() {
      if (!this.devUserId) return alert("请输入 user_id");
      try {
        const res = await fetch(`/api/employee/list?user_id=${encodeURIComponent(this.devUserId)}`);
        if (!res.ok) {
          const t = await res.json();
          throw new Error(t.error || "forbidden");
        }
        this.emps = await res.json();
      } catch (e) {
        alert("加载员工列表失败: " + (e.message || e));
        this.emps = [];
      }
    },

    startEdit(e) {
      this.editMode = true;
      this.form.id = e.id;
      this.form.name = e.name;
      this.form.edu = e.edu;
      this.form.level = e.level;
      this.form.titles = (e.titles || []).join(",");
      this.form.extra_points = e.extra_points;
      this.form.wecom_user_id = e.wecom_user_id;
      this.form.is_admin = e.is_admin;
      // 滚动到表单（手机友好）
      window.scrollTo({ top: 0, behavior: 'smooth' });
    },

    cancelEdit() {
      this.editMode = false;
      this.resetForm();
    },

    resetForm() {
      this.form = { id: null, name: "", edu: "", level: "", titles: "", extra_points: 0, wecom_user_id: "", is_admin: false };
    },

    async submitForm() {
      // 验证至少姓名
      if (!this.form.name) return alert("请填写姓名");
      const payload = {
        name: this.form.name,
        edu: this.form.edu || "other",
        level: this.form.level,
        titles: this.form.titles ? this.form.titles.split(",").map(s => s.trim()).filter(Boolean) : [],
        extra_points: Number(this.form.extra_points) || 0,
        wecom_user_id: this.form.wecom_user_id || null,
        is_admin: !!this.form.is_admin
      };

      try {
        if (this.editMode && this.form.id) {
          const res = await fetch(`/api/employee/${this.form.id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
          });
          if (!res.ok) {
            const t = await res.json();
            throw new Error(t.error || 'update failed');
          }
          alert('更新成功');
        } else {
          const res = await fetch('/api/employee', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
          });
          if (!res.ok) {
            const t = await res.json();
            throw new Error(t.error || 'add failed');
          }
          const d = await res.json();
          alert(`添加成功，ID: ${d.id}`);
        }
        // 重新加载列表
        if (this.me && this.me.is_admin) await this.loadList();
        this.cancelEdit();
      } catch (e) {
        alert('保存失败: ' + (e.message || e));
      }
    },

    async exportExcel() {
      if (!this.devUserId) return alert("请输入 user_id");
      const url = `/api/export?user_id=${encodeURIComponent(this.devUserId)}`;
      // 在新窗口打开触发下载
      window.open(url, '_blank');
    },

    searchList() {
      // computed filteredEmps 会自动响应
    }
  }
}).mount("#app");
