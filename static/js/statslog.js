$(document).ready(function () {
    $.ajax({
        url: "/api/user-task-stats",
        method: "GET",
        success: function (response) {
            console.log("Response received:", response);

            if (response.status === "success") {
                const taskStatsObj = response.data;
                console.log("Task stats:", taskStatsObj);

                const taskStats = Object.entries(taskStatsObj).map(([status, count]) => ({
                    status,
                    count
                }));

                const labels = taskStats.map(item => item.status);
                const counts = taskStats.map(item => item.count);

                const ctx = document.getElementById("taskStatsChart").getContext("2d");
                new Chart(ctx, {
                    type: "pie",
                    data: {
                        labels: labels,
                        datasets: [{
                            data: counts,
                            backgroundColor: [
                                "rgba(76, 175, 80, 0.8)",
                                "rgba(255, 193, 7, 0.8)",
                                "rgba(244, 67, 54, 0.8)",
                                "rgba(33, 150, 243, 0.8)",
                                "rgba(156, 39, 176, 0.8)"
                            ]
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: {
                            legend: {
                                position: "bottom"
                            },
                            title: {
                                display: true,
                                text: "Your Task Stats"
                            }
                        }
                    }
                });
            } else {
                console.error("❌ Error:", response.message);
            }
        },
        error: function (xhr, status, error) {
            console.error("❌ AJAX Error:", error);
        }
    });


    $(".Sidebar .nav-link").each(function () {
        if (this.href === window.location.href) {
            $(this).addClass("active").css("font-weight", "bold");
        } else {
            $(this).removeClass("active");
        }
    });

});
