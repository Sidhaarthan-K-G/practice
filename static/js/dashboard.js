$(document).ready(function () {
    // 🔹 Toast utility
    function getToastContainer() {
        let container = document.getElementById("flashMessageContainer");
        if (!container) {
            container = document.createElement("div");
            container.id = "flashMessageContainer";
            Object.assign(container.style, {
                position: "fixed",
                top: "1rem",
                right: "1rem",
                zIndex: 9999,
                display: "flex",
                flexDirection: "column",
                gap: "0.5rem",
            });
            document.body.appendChild(container);
        }
        return container;
    }

    function showFlashMessage(message, type = "success") {
        const container = getToastContainer();
        const flashBox = document.createElement("div");
        flashBox.className = `toast-message toast-${type}`;
        Object.assign(flashBox.style, {
            backgroundColor: type === "success" ? "#d4edda" : "#f8d7da",
            color: type === "success" ? "#155724" : "#721c24",
            padding: "12px 18px",
            borderRadius: "6px",
            boxShadow: "0 3px 8px rgba(0,0,0,0.15)",
            opacity: "0",
            transform: "translateX(100%)",
            transition: "opacity 0.4s ease, transform 0.4s ease",
            cursor: "pointer",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            fontWeight: "600",
            fontSize: "14px",
        });

        flashBox.innerHTML = `
            <span>
                <i class="fa-solid ${type === "success" ? "fa-check-circle" : "fa-exclamation-circle"} me-2"></i>
                ${message}
            </span>
            <span style="margin-left: 15px; font-weight: bold; user-select:none;">✖</span>
        `;

        flashBox.onclick = () => {
            flashBox.style.opacity = "0";
            flashBox.style.transform = "translateX(100%)";
            setTimeout(() => container.removeChild(flashBox), 400);
        };

        container.appendChild(flashBox);

        requestAnimationFrame(() => {
            flashBox.style.opacity = "1";
            flashBox.style.transform = "translateX(0)";
        });

        setTimeout(() => {
            flashBox.style.opacity = "0";
            flashBox.style.transform = "translateX(100%)";
            setTimeout(() => {
                if (container.contains(flashBox)) container.removeChild(flashBox);
            }, 400);
        }, 4000);
    }

    function formatStatusOption(state) {
        if (!state.id) return state.text;
        const icons = {
            "Not Done": "fa-hourglass-start text-secondary",
            "In Progress": "fa-spinner text-warning",
            "Done": "fa-check-circle text-success",
            "Overdue": "fa-clock text-danger"
        };
        const icon = icons[state.text.trim()] || "fa-circle";
        return $(`<span><i class="fas ${icon} me-2"></i>${state.text}</span>`);
    }

    function showSpinnerInTable(tableSelector, colspan) {
        const tbody = $(`${tableSelector} tbody`);
        tbody.html(`
            <tr>
                <td colspan="${colspan}" style="text-align:center; padding: 2rem;">
                    <div style="color: white;">
                        <div class="spinner-border" style="color: white;" role="status">
                            <span class="visually-hidden">Loading...</span>
                        </div>
                        <div style="margin-top: 1rem;">Loading data...</div>
                    </div>
                </td>
            </tr>
        `);
    }

    function clearTableBody(tableSelector) {
        $(`${tableSelector} tbody`).empty();
    }

    function markOverdueTasks() {
        const rows = document.querySelectorAll("#tasktable tbody tr");
        const today = new Date();
        today.setHours(0, 0, 0, 0);

        rows.forEach(row => {
            const dueDateCell = row.querySelector("td:nth-child(2)");
            const taskId = row.dataset.taskid;
            if (!dueDateCell || !taskId) return;

            const dueDateStr = dueDateCell.textContent.trim();
            const dueDate = new Date(dueDateStr);
            dueDate.setHours(0, 0, 0, 0);

            const statusSelect = row.querySelector("td:nth-child(4) select");
            const currentStatus = statusSelect ? statusSelect.value.trim() : "Overdue";

            if (dueDate < today && currentStatus !== "Overdue" && currentStatus !== "Done") {
                if (statusSelect) {
                    statusSelect.value = "Overdue";
                    $(statusSelect).trigger("change.select2");
                }

                $(row).find("select, input, textarea, button").each(function () {
                    const isDeleteButton = $(this).hasClass("delete-task-btn") || $(this).find(".fa-trash-can").length > 0;
                    if (!isDeleteButton) {
                        $(this).prop("disabled", true);
                    }
                });

                $.ajax({
                    url: '/api/update_task_status',
                    method: 'POST',
                    contentType: 'application/json',
                    data: JSON.stringify({ task_id: taskId, status: "Overdue" }),
                    success: () => console.log(`Task ${taskId} marked as overdue`),
                    error: () => console.error(`Failed to update task ${taskId} as overdue`)
                });
            }
        });
    }

    async function fetchTasks() {
        showSpinnerInTable("#tasktable", 5);
        const startTime = Date.now();
        function hideSpinnerAndRender(renderFn) {
            const elapsed = Date.now() - startTime;
            const delay = Math.max(0, 2000 - elapsed);
            setTimeout(renderFn, delay);
        }
        $.ajax({
            url: "/api/get_tasks",
            method: "GET",
            success: function (data) {
                hideSpinnerAndRender(function() {
                    const taskBody = $("#taskTableBody");
                    taskBody.empty();
                    if (data?.tasks?.length > 0) {
                    data.tasks.forEach((task) => {
                        const status = task.status.toLowerCase();
                        let statusHtml = "";
                        if (status === "overdue") {
                            statusHtml = `
                                <div class="form-select readonly-dropdown">
                                    <i class="fas fa-clock text-danger me-2"></i> Overdue
                                </div>
                            `;
                        } else {
                            statusHtml = `
                                <select class="form-select status-select" data-task-id="${task.task_id}">
                                    <option value="Not Done" ${task.status === "Not Done" ? "selected" : ""}>Not Done</option>
                                    <option value="In Progress" ${task.status === "In Progress" ? "selected" : ""}>In Progress</option>
                                    <option value="Done" ${task.status === "Done" ? "selected" : ""}>Done</option>
                                </select>
                            `;
                        }
                        const row = `
                            <tr data-taskid="${task.task_id}" data-email="${task.email || ''}">
                                <td>${task.task}</td>
                                <td>${task.due_date}</td>
                                <td>${task.priority}</td>
                                <td>${statusHtml}</td>
                                <td>
                                    <button class="btn btn-sm btn-danger delete-task-btn" data-task-id="${task.task_id}">
                                        <i class="fa-solid fa-trash-can"></i>
                                    </button>
                                </td>
                            </tr>
                        `;
                        taskBody.append(row);
                    });

                    // Initialize Select2 for better dropdown UI
                    $(".status-select").select2({
                        width: "100%",
                        minimumResultsForSearch: Infinity
                    });

                    // Bind delete event
                    $(".delete-task-btn").click(function () {
                        const taskId = $(this).data("task-id");
                        deleteTask(taskId);
                    });

                    // Call overdue validation after rendering
                    markOverdueTasks();
                    } else {
                        taskBody.html("<tr><td colspan='5' class='text-center'>No tasks found</td></tr>");
                    }
                });
            },
            error: function (err) {
                hideSpinnerAndRender(function() {
                    const taskBody = $("#taskTableBody");
                    taskBody.empty();
                    console.error("Error fetching tasks:", err);
                });
            }
        });
    }




    $("#statusfilter").on("change", function () {
        const selectedStatus = $(this).val().toLowerCase();
        $("#tasktable tbody tr").each(function () {
            const statusText = $(this).find(".status-select").val()?.toLowerCase() || "overdue";
            $(this).toggle(selectedStatus === "all" || statusText === selectedStatus);
        });
    });

    function update() {
        const updates = [];
        $('#tasktable tbody tr').each(function () {
            const task_id = $(this).data("taskid");  // ✅ match attribute
            const status = $(this).find('select.status-select').val();
            const email = $(this).data("email");

            if (task_id && status) {
                updates.push({ task_id: task_id, status: status, email: email });
            }
        });
        console.log("Updates payload:", updates);

        if (updates.length === 0) {
            showFlashMessage("No updates to process.", "error");
            return;
        }

        $.ajax({
            url: "/api/update_tasks",
            method: "POST",
            contentType: "application/json",
            data: JSON.stringify(updates),
            success: () => {
                showFlashMessage("Tasks updated successfully", "success");
                fetchTasks();
            },
            error: () => showFlashMessage("Status update failed", "error")
        });
    }


    $(document).on("click", ".delete-task-btn", function () {
        const row = $(this).closest("tr");
        const taskId = row.attr("data-taskid");

        if (!taskId) {
            showFlashMessage("Missing task ID.", "error");
            return;
        }

        if (confirm("Are you sure you want to delete this task?")) {
            $.ajax({
                url: "/api/delete_tasks",
                method: "POST",
                contentType: "application/json",
                data: JSON.stringify({ task_id: taskId }),
                success: function () {
                    row.remove();
                    showFlashMessage("Task deleted successfully", "success");
                },
                error: function () {
                    showFlashMessage("Unable to delete the task.", "error");
                }
            });
        }
    });

    $("#saveBtn").on("click", function () {
        update();
    });

    const taskForm = $('#taskForm');
    if (taskForm.length) {
        taskForm.on('submit', function (e) {
            e.preventDefault();
            const formData = new FormData(this);
            const rawDate = formData.get("date");
            if (rawDate) {
                const date = new Date(rawDate);
                date.setHours(0, 0, 0, 0);
                const normalized = date.toISOString().split("T")[0];
                formData.set("date", normalized);
            }

            $.ajax({
                url: '/new_task',
                method: 'POST',
                data: formData,
                processData: false,
                contentType: false,
                success: function () {
                    showFlashMessage("Task added successfully!", "success");
                    setTimeout(() => window.location.href = "/dashboard", 4500);
                },
                error: function () {
                    showFlashMessage("Failed to add task!", "error");
                }
            });
        });
    }

    fetchTasks();
    window.addEventListener('pageshow', function (event) {
    if (event.persisted || performance.getEntriesByType("navigation")[0]?.type === "back_forward") {
        window.location.reload();
    }
});
});
