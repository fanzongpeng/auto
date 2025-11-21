// 接口自动化测试平台 - 主JavaScript文件
// 使用模块化方式重构

// 全局状态管理
const AppState = {
    currentEnvironments: [],
    currentProjects: [],
    currentInterfaces: [],
    currentTestCases: [],
    currentTestRecords: [],
    currentEmailConfigs: [],
    currentEmailNotifications: [],
    currentScheduledTasks: [],
    currentTestData: [],
    sceneSteps: []
};

// 工具函数模块
const Utils = {
    // 获取项目名称
    getProjectName(projectId) {
        if (!projectId || !AppState.currentProjects || !Array.isArray(AppState.currentProjects)) {
            return '未知项目';
        }
        const project = AppState.currentProjects.find(p => p.id == projectId);
        return project ? project.name : '未知项目';
    },

    // 获取接口名称
    getInterfaceName(interfaceId) {
        const iface = AppState.currentInterfaces.find(i => i.id == interfaceId);
        return iface ? `${this.getProjectName(iface.project_id)} - ${iface.name}` : '未知接口';
    },

    // 获取测试用例项目名称
    getTestCaseProjectName(interfaceId) {
        const iface = AppState.currentInterfaces.find(i => i.id == interfaceId);
        return iface ? this.getProjectName(iface.project_id) : '未知项目';
    },

    // 生成分页HTML
    generatePaginationHtml(pagination, loadCallback) {
        if (!pagination || pagination.total_pages <= 1) {
            return '';
        }

        const currentPage = pagination.current_page;
        const totalPages = pagination.total_pages;
        let paginationHtml = '<div class="pagination" style="margin-top: 15px; text-align: center;">';
        paginationHtml += `<span>共 ${pagination.total_count} 条记录，第 ${currentPage} 页，共 ${totalPages} 页 &nbsp; </span>`;

        // 上一页
        if (currentPage > 1) {
            paginationHtml += `<button onclick="goToPage(${currentPage - 1}, ${loadCallback.name})" style="padding: 5px 10px; margin: 0 2px;">上一页</button>`;
        } else {
            paginationHtml += `<button disabled style="padding: 5px 10px; margin: 0 2px; opacity: 0.5;">上一页</button>`;
        }

        // 页码
        const startPage = Math.max(1, currentPage - 2);
        const endPage = Math.min(totalPages, currentPage + 2);

        for (let i = startPage; i <= endPage; i++) {
            if (i === currentPage) {
                paginationHtml += `<button class="active" style="padding: 5px 10px; margin: 0 2px; background-color: #007bff; color: white;">${i}</button>`;
            } else {
                paginationHtml += `<button onclick="goToPage(${i}, ${loadCallback.name})" style="padding: 5px 10px; margin: 0 2px;">${i}</button>`;
            }
        }

        // 下一页
        if (currentPage < totalPages) {
            paginationHtml += `<button onclick="goToPage(${currentPage + 1}, ${loadCallback.name})" style="padding: 5px 10px; margin: 0 2px;">下一页</button>`;
        } else {
            paginationHtml += `<button disabled style="padding: 5px 10px; margin: 0 2px; opacity: 0.5;">下一页</button>`;
        }

        paginationHtml += '</div>';

        return paginationHtml;
    },

    // 跳转到指定页
    goToPage(page, loadFunction) {
        loadFunction(page);
    }
};

// API请求模块
const ApiClient = {
    // 通用GET请求
    get(url) {
        return fetch(url).then(response => response.json());
    },

    // 通用POST请求
    post(url, data) {
        return fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        }).then(response => response.json());
    },

    // 通用PUT请求
    put(url, data) {
        return fetch(url, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        }).then(response => response.json());
    },

    // 通用DELETE请求
    delete(url) {
        return fetch(url, {
            method: 'DELETE'
        }).then(response => response.json());
    }
};

// 环境管理模块
const EnvironmentModule = {
    load(page = 1) {
        const projectId = document.getElementById('environmentProjectSelect')?.value;
        let url = `/api/environments?page=${page}&page_size=10`;

        if (projectId) {
            url += `&project_id=${projectId}`;
        }

        ApiClient.get(url).then(result => {
            AppState.currentEnvironments = result.data;
            const container = document.getElementById('environmentList');
            if (container) {
                let tableHtml = `
                    <table>
                        <thead>
                            <tr>
                                <th>项目</th>
                                <th>名称</th>
                                <th>基础URL</th>
                                <th>描述</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                `;

                result.data.forEach(env => {
                    tableHtml += `
                        <tr>
                            <td>${Utils.getProjectName(env.project_id)}</td>
                            <td>${env.name}</td>
                            <td>${env.base_url}</td>
                            <td>${env.description || ''}</td>
                            <td>
                                <div class="action-buttons">
                                    <button class="secondary" onclick="EnvironmentModule.edit(${env.id})">编辑</button>
                                    <button class="danger" onclick="EnvironmentModule.delete(${env.id})">删除</button>
                                </div>
                            </td>
                        </tr>
                    `;
                });

                tableHtml += `</tbody></table>`;

                // 添加分页控件
                const paginationHtml = Utils.generatePaginationHtml(result.pagination, this.load);
                container.innerHTML = tableHtml + paginationHtml;
            }
        }).catch(error => console.error('Error loading environments:', error));
    },

    add() {
        const projectId = document.getElementById('envProjectId').value;
        const name = document.getElementById('envName').value;
        const baseUrl = document.getElementById('envBaseUrl').value;
        const headers = document.getElementById('envHeaders').value;
        const description = document.getElementById('envDescription').value;

        ApiClient.post('/api/environments', {
            project_id: projectId ? parseInt(projectId) : null,
            name: name,
            base_url: baseUrl,
            headers: headers ? JSON.parse(headers) : {},
            description: description
        }).then(data => {
            if (data.message) {
                alert('环境添加成功');
                closeModal('addEnvironmentModal');
                this.resetForm();
                this.load();
            }
        }).catch(error => console.error('Error adding environment:', error));
    },

    edit(id) {
        const env = AppState.currentEnvironments.find(e => e.id === id);
        if (env) {
            document.getElementById('envProjectId').value = env.project_id || '';
            document.getElementById('envName').value = env.name;
            document.getElementById('envBaseUrl').value = env.base_url;
            document.getElementById('envHeaders').value = env.headers || '{}';
            document.getElementById('envDescription').value = env.description || '';

            const saveBtn = document.querySelector('#addEnvironmentModal button');
            saveBtn.textContent = '更新环境';
            saveBtn.onclick = () => this.update(id);
            showModal('addEnvironmentModal');
        }
    },

    update(id) {
        const projectId = document.getElementById('envProjectId').value;
        const name = document.getElementById('envName').value;
        const baseUrl = document.getElementById('envBaseUrl').value;
        const headers = document.getElementById('envHeaders').value;
        const description = document.getElementById('envDescription').value;

        ApiClient.put(`/api/environments/${id}`, {
            project_id: projectId ? parseInt(projectId) : null,
            name: name,
            base_url: baseUrl,
            headers: headers ? JSON.parse(headers) : {},
            description: description
        }).then(data => {
            if (data.message) {
                alert('环境更新成功');
                closeModal('addEnvironmentModal');
                this.resetForm();
                const saveBtn = document.querySelector('#addEnvironmentModal button');
                saveBtn.textContent = '保存环境';
                saveBtn.onclick = () => this.add();
                this.load();
            }
        }).catch(error => console.error('Error updating environment:', error));
    },

    delete(id) {
        if (confirm('确定要删除这个环境吗？')) {
            ApiClient.delete(`/api/environments/${id}`).then(data => {
                alert('环境删除成功');
                this.load();
            }).catch(error => console.error('Error deleting environment:', error));
        }
    },

    resetForm() {
        document.getElementById('envProjectId').value = '';
        document.getElementById('envName').value = '';
        document.getElementById('envBaseUrl').value = '';
        document.getElementById('envHeaders').value = '{}';
        document.getElementById('envDescription').value = '';
    }
};

// 项目管理模块
const ProjectModule = {
    load(page = 1) {
        ApiClient.get(`/api/projects?page=${page}&page_size=10`).then(result => {
            AppState.currentProjects = result.data;
            const container = document.getElementById('projectList');
            if (container) {
                let tableHtml = `
                    <table>
                        <thead>
                            <tr>
                                <th>名称</th>
                                <th>描述</th>
                                <th>创建时间</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                `;

                result.data.forEach(proj => {
                    tableHtml += `
                        <tr>
                            <td>${proj.name}</td>
                            <td>${proj.description || ''}</td>
                            <td>${proj.created_at}</td>
                            <td>
                                <div class="action-buttons">
                                    <button class="secondary" onclick="ProjectModule.edit(${proj.id})">编辑</button>
                                    <button class="danger" onclick="ProjectModule.delete(${proj.id})">删除</button>
                                </div>
                            </td>
                        </tr>
                    `;
                });

                tableHtml += `</tbody></table>`;

                // 添加分页控件
                const paginationHtml = Utils.generatePaginationHtml(result.pagination, this.load);
                container.innerHTML = tableHtml + paginationHtml;
            }

            // 更新项目选择下拉框
            this.updateProjectSelects();
        }).catch(error => console.error('Error loading projects:', error));
    },

    updateProjectSelects() {
        const projectSelects = [
            document.getElementById('interfaceProjectSelect'),
            document.getElementById('addInterfaceProjectId'),
            document.getElementById('environmentProjectSelect'),
            document.getElementById('envProjectId'),
            document.getElementById('testCaseProjectSelect')
        ];

        projectSelects.forEach(select => {
            if (select) {
                const currentValue = select.value;
                select.innerHTML = '<option value="">请选择项目</option>';
                AppState.currentProjects.forEach(proj => {
                    const option = document.createElement('option');
                    option.value = proj.id;
                    option.textContent = proj.name;
                    select.appendChild(option);
                });
                select.value = currentValue;
            }
        });
    },

    add() {
        const name = document.getElementById('projectName').value;
        const description = document.getElementById('projectDescription').value;

        ApiClient.post('/api/projects', {
            name: name,
            description: description
        }).then(data => {
            if (data.id) {
                alert('项目添加成功');
                closeModal('addProjectModal');
                this.resetForm();
                this.load();
            }
        }).catch(error => console.error('Error adding project:', error));
    },

    edit(id) {
        const proj = AppState.currentProjects.find(p => p.id === id);
        if (proj) {
            document.getElementById('projectName').value = proj.name;
            document.getElementById('projectDescription').value = proj.description || '';

            const saveBtn = document.querySelector('#addProjectModal button');
            saveBtn.textContent = '更新项目';
            saveBtn.onclick = () => this.update(id);
            showModal('addProjectModal');
        }
    },

    update(id) {
        const name = document.getElementById('projectName').value;
        const description = document.getElementById('projectDescription').value;

        ApiClient.put(`/api/projects/${id}`, {
            name: name,
            description: description
        }).then(data => {
            if (data.message) {
                alert('项目更新成功');
                closeModal('addProjectModal');
                this.resetForm();
                const saveBtn = document.querySelector('#addProjectModal button');
                saveBtn.textContent = '保存项目';
                saveBtn.onclick = () => this.add();
                this.load();
            }
        }).catch(error => console.error('Error updating project:', error));
    },

    delete(id) {
        if (confirm('确定要删除这个项目吗？注意：这将删除该项目下的所有接口和用例！')) {
            ApiClient.delete(`/api/projects/${id}`).then(data => {
                alert('项目删除成功');
                this.load();
                InterfaceModule.load();
                TestCaseModule.load();
            }).catch(error => console.error('Error deleting project:', error));
        }
    },

    resetForm() {
        document.getElementById('projectName').value = '';
        document.getElementById('projectDescription').value = '';
    }
};

// 接口管理模块
const InterfaceModule = {
    load(page = 1) {
        const projectId = document.getElementById('interfaceProjectSelect')?.value;
        let url = `/api/interfaces?page=${page}&page_size=10`;

        if (projectId) {
            url += `&project_id=${projectId}`;
        }

        ApiClient.get(url).then(result => {
            AppState.currentInterfaces = result.data;
            const container = document.getElementById('interfaceList');
            if (container) {
                let tableHtml = `
                    <table>
                        <thead>
                            <tr>
                                <th>项目</th>
                                <th>名称</th>
                                <th>URL</th>
                                <th>方法</th>
                                <th>描述</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                `;

                result.data.forEach(iface => {
                    tableHtml += `
                        <tr>
                            <td>${Utils.getProjectName(iface.project_id)}</td>
                            <td>${iface.name}</td>
                            <td>${iface.url}</td>
                            <td>${iface.method}</td>
                            <td>${iface.description || ''}</td>
                            <td>
                                <div class="action-buttons">
                                    <button class="secondary" onclick="InterfaceModule.edit(${iface.id})">编辑</button>
                                    <button class="danger" onclick="InterfaceModule.delete(${iface.id})">删除</button>
                                </div>
                            </td>
                        </tr>
                    `;
                });

                tableHtml += `</tbody></table>`;

                // 添加分页控件
                const paginationHtml = Utils.generatePaginationHtml(result.pagination, this.load);
                container.innerHTML = tableHtml + paginationHtml;

                // 更新用例管理中的接口选择
                this.updateInterfaceSelects();
            }
        }).catch(error => console.error('Error loading interfaces:', error));
    },

    updateInterfaceSelects() {
        const selects = [
            document.getElementById('testCaseInterfaceSelect'),
            document.getElementById('addTestCaseInterfaceId')
        ];

        selects.forEach(select => {
            if (select) {
                const currentValue = select.value;
                select.innerHTML = '<option value="">请选择接口</option>';
                AppState.currentInterfaces.forEach(iface => {
                    const option = document.createElement('option');
                    option.value = iface.id;
                    option.textContent = `${Utils.getProjectName(iface.project_id)} - ${iface.name}`;
                    select.appendChild(option);
                });
                select.value = currentValue;
            }
        });
    },

    add() {
        const projectId = document.getElementById('addInterfaceProjectId').value;
        const name = document.getElementById('interfaceName').value;
        const url = document.getElementById('interfaceUrl').value;
        const method = document.getElementById('interfaceMethod').value;
        const headers = document.getElementById('interfaceHeaders').value;
        const description = document.getElementById('interfaceDescription').value;

        ApiClient.post('/api/interfaces', {
            project_id: parseInt(projectId),
            name: name,
            url: url,
            method: method,
            headers: headers ? JSON.parse(headers) : {},
            params: {},
            body: {},
            description: description
        }).then(data => {
            if (data.id) {
                alert('接口添加成功');
                closeModal('addInterfaceModal');
                this.resetForm();
                this.load();
            }
        }).catch(error => console.error('Error adding interface:', error));
    },

    edit(id) {
        const iface = AppState.currentInterfaces.find(i => i.id === id);
        if (iface) {
            document.getElementById('addInterfaceProjectId').value = iface.project_id;
            document.getElementById('interfaceName').value = iface.name;
            document.getElementById('interfaceUrl').value = iface.url;
            document.getElementById('interfaceMethod').value = iface.method;
            document.getElementById('interfaceHeaders').value = iface.headers || '{}';
            document.getElementById('interfaceDescription').value = iface.description || '';

            const saveBtn = document.querySelector('#addInterfaceModal button');
            saveBtn.textContent = '更新接口';
            saveBtn.onclick = () => this.update(id);
            showModal('addInterfaceModal');
        }
    },

    update(id) {
        const projectId = document.getElementById('addInterfaceProjectId').value;
        const name = document.getElementById('interfaceName').value;
        const url = document.getElementById('interfaceUrl').value;
        const method = document.getElementById('interfaceMethod').value;
        const headers = document.getElementById('interfaceHeaders').value;
        const description = document.getElementById('interfaceDescription').value;

        ApiClient.put(`/api/interfaces/${id}`, {
            project_id: parseInt(projectId),
            name: name,
            url: url,
            method: method,
            headers: headers ? JSON.parse(headers) : {},
            params: {},
            body: {},
            description: description
        }).then(data => {
            if (data.message) {
                alert('接口更新成功');
                closeModal('addInterfaceModal');
                this.resetForm();
                const saveBtn = document.querySelector('#addInterfaceModal button');
                saveBtn.textContent = '保存接口';
                saveBtn.onclick = () => this.add();
                this.load();
            }
        }).catch(error => console.error('Error updating interface:', error));
    },

    delete(id) {
        if (confirm('确定要删除这个接口吗？注意：这将删除该接口下的所有用例！')) {
            ApiClient.delete(`/api/interfaces/${id}`).then(data => {
                alert('接口删除成功');
                this.load();
                TestCaseModule.load();
            }).catch(error => console.error('Error deleting interface:', error));
        }
    },

    resetForm() {
        document.getElementById('interfaceName').value = '';
        document.getElementById('interfaceUrl').value = '';
        document.getElementById('interfaceHeaders').value = '{}';
        document.getElementById('interfaceDescription').value = '';
    }
};

// 测试用例管理模块
const TestCaseModule = {
    load() {
        const interfaceId = document.getElementById('testCaseInterfaceSelect')?.value;
        let url = '/api/test_cases';
        if (interfaceId) {
            url += `?interface_id=${interfaceId}`;
        }

        ApiClient.get(url).then(data => {
            AppState.currentTestCases = data;
            const container = document.getElementById('testCaseList');
            if (container) {
                container.innerHTML = `
                    <table>
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>所属项目</th>
                                <th>所属接口</th>
                                <th>用例名称</th>
                                <th>类型</th>
                                <th>描述</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${data.map(tc => `
                                <tr>
                                    <td>${tc.id}</td>
                                    <td>${this.getTestCaseProjectName(tc.interface_id)}</td>
                                    <td>${Utils.getInterfaceName(tc.interface_id)}</td>
                                    <td>${tc.name}</td>
                                    <td>${tc.is_scene ? '场景用例' : '接口用例'}</td>
                                    <td>${tc.description || ''}</td>
                                    <td>
                                        <div class="action-buttons">
                                            <button class="primary" onclick="TestCaseModule.execute(${tc.id})">执行用例</button>
                                            <button class="secondary" onclick="TestCaseModule.viewResult(${tc.id})">查看结果</button>
                                            <button class="secondary" onclick="TestCaseModule.duplicate(${tc.id})">复制用例</button>
                                            <button class="secondary" onclick="TestCaseModule.edit(${tc.id})">编辑</button>
                                            <button class="danger" onclick="TestCaseModule.delete(${tc.id})">删除</button>
                                        </div>
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                `;

                // 更新执行和报告中的用例选择
                this.updateTestCaseSelects();
            }
        }).catch(error => console.error('Error loading test cases:', error));
    },

    getTestCaseProjectName(interfaceId) {
        const iface = AppState.currentInterfaces.find(i => i.id == interfaceId);
        return iface ? Utils.getProjectName(iface.project_id) : '未知项目';
    },

    updateTestCaseSelects() {
        const selects = [
            document.getElementById('executionTestCase'),
            document.getElementById('reportTestCase')
        ];

        selects.forEach(select => {
            if (select) {
                const currentValue = select.value;
                select.innerHTML = '<option value="">请选择用例</option>';
                AppState.currentTestCases.forEach(tc => {
                    const option = document.createElement('option');
                    option.value = tc.id;
                    option.textContent = `${tc.name} (${tc.is_scene ? '场景' : '接口'})`;
                    select.appendChild(option);
                });
                select.value = currentValue;
            }
        });
    },

    execute(caseId) {
        // 从已加载的用例数据中找到指定ID的用例
        const testCase = AppState.currentTestCases.find(tc => tc.id == caseId);
        if (!testCase) {
            alert('找不到指定的测试用例');
            return;
        }

        const interfaceId = testCase.interface_id;
        if (!interfaceId) {
            alert('测试用例未关联接口');
            return;
        }

        const interfaceInfo = AppState.currentInterfaces.find(iface => iface.id == interfaceId);
        if (!interfaceInfo) {
            alert('找不到指定的接口信息');
            return;
        }

        const projectId = interfaceInfo.project_id;

        let envUrl = '/api/environments';
        if (projectId) {
            envUrl += `?project_id=${projectId}`;
        }

        ApiClient.get(envUrl).then(environments => {
            if (environments.length === 0) {
                alert('该项目下没有配置环境，无法执行用例');
                return;
            }

            let envOptions = '';
            environments.forEach(env => {
                envOptions += `<option value="${env.id}">${env.name} - ${env.base_url}</option>`;
            });

            const envSelectHtml = `
                <div id="executeTestCaseModal" class="modal" style="display: block; z-index: 10000;">
                    <div class="modal-content" style="max-width: 500px; margin: 10% auto;">
                        <h3>选择执行环境</h3>
                        <div class="form-group">
                            <label>环境:</label>
                            <select id="executionEnvironmentSelect" style="width: 100%; padding: 8px;">
                                ${envOptions}
                            </select>
                        </div>
                        <div style="margin-top: 20px; text-align: right;">
                            <button onclick="TestCaseModule.executeWithEnv(${caseId})" style="padding: 8px 16px; margin-right: 10px;">执行</button>
                            <button onclick="closeModal('executeTestCaseModal')" style="padding: 8px 16px;">取消</button>
                        </div>
                    </div>
                </div>
                <div class="modal-backdrop" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); z-index: 9999;"></div>
            `;

            const tempDiv = document.createElement('div');
            tempDiv.innerHTML = envSelectHtml;

            const modal = tempDiv.querySelector('#executeTestCaseModal');
            const backdrop = tempDiv.querySelector('.modal-backdrop');

            document.body.appendChild(backdrop);
            document.body.appendChild(modal);

            backdrop.addEventListener('click', function () {
                document.body.removeChild(backdrop);
                document.body.removeChild(modal);
            });
        }).catch(error => {
            console.error('获取环境列表时出错:', error);
            alert('获取环境列表时出错: ' + error.message);
        });
    },

    executeWithEnv(caseId) {
        const envSelect = document.getElementById('executionEnvironmentSelect');
        const environmentId = parseInt(envSelect.value);

        if (!environmentId) {
            alert('请选择执行环境');
            return;
        }

        ApiClient.post('/api/execute_test', {
            case_id: caseId,
            env_id: environmentId
        }).then(data => {
            const modal = document.getElementById('executeTestCaseModal');
            const backdrop = document.querySelector('.modal-backdrop');
            if (modal) modal.remove();
            if (backdrop) backdrop.remove();

            alert(`用例执行完成！状态: ${data.status}\n消息: ${data.message || '执行成功'}`);
            console.log('执行结果:', data);

            location.reload();
        }).catch(error => {
            const modal = document.getElementById('executeTestCaseModal');
            const backdrop = document.querySelector('.modal-backdrop');
            if (modal) modal.remove();
            if (backdrop) backdrop.remove();

            console.error('执行用例时出错:', error);
            alert('执行用例时出错: ' + error.message);
        });
    },

    viewResult(caseId) {
        window.location.href = `/reports?case_id=${caseId}`;
    },

    add() {
        // 收集新参数配置的数据
        const queryParams = {};
        document.querySelectorAll('#queryParamContainer .param-row').forEach(row => {
            const keyInput = row.querySelector('.param-name');
            const valueInput = row.querySelector('.param-value');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                queryParams[keyInput.value.trim()] = valueInput.value.trim();
            }
        });

        const pathParams = {};
        document.querySelectorAll('#pathParamContainer .param-row').forEach(row => {
            const keyInput = row.querySelector('.param-name');
            const valueInput = row.querySelector('.param-value');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                pathParams[keyInput.value.trim()] = valueInput.value.trim();
            }
        });

        const bodyParams = {};
        document.querySelectorAll('#bodyParamContainer .param-row').forEach(row => {
            const keyInput = row.querySelector('.param-name');
            const valueInput = row.querySelector('.param-value');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                bodyParams[keyInput.value.trim()] = valueInput.value.trim();
            }
        });

        const headers = {};
        document.querySelectorAll('#headersContainer .header-row').forEach(row => {
            const keyInput = row.querySelector('.header-name');
            const valueInput = row.querySelector('.header-value');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                headers[keyInput.value.trim()] = valueInput.value.trim();
            }
        });

        const expectedResponse = {};
        document.querySelectorAll('#expectedResponseContainer .param-row').forEach(row => {
            const keyInput = row.querySelector('.param-name');
            const valueInput = row.querySelector('.param-value');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                expectedResponse[keyInput.value.trim()] = valueInput.value.trim();
            }
        });

        const preOperations = document.getElementById('preOperationIds').value;
        const postOperations = document.getElementById('postOperationIds').value;

        // 获取请求体类型和内容
        const requestBodyType = document.getElementById('requestBodyType').value;
        let bodyContent = {};
        switch (requestBodyType) {
            case 'json':
                const jsonBody = document.getElementById('testCaseJsonBody').value;
                try {
                    bodyContent = jsonBody ? JSON.parse(jsonBody) : {};
                } catch (e) {
                    alert('JSON格式错误: ' + e.message);
                    return;
                }
                break;
            case 'raw':
                bodyContent = document.getElementById('testCaseRawBody').value;
                break;
            case 'form-data':
                const formDataParams = {};
                document.querySelectorAll('#formDataParams .param-row').forEach(row => {
                    const keyInput = row.querySelector('.param-name');
                    const valueInput = row.querySelector('.param-value');
                    if (keyInput && valueInput && keyInput.value.trim() !== '') {
                        formDataParams[keyInput.value.trim()] = valueInput.value.trim();
                    }
                });
                bodyContent = formDataParams;
                break;
            default:
                bodyContent = {};
        }

        // 收集参数化数据
        const parameterizedData = {};
        document.querySelectorAll('#parameterizedContainer .param-row').forEach(row => {
            const keyInput = row.querySelector('.param-name');
            const valueInput = row.querySelector('.param-array');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                try {
                    parameterizedData[keyInput.value.trim()] = JSON.parse(valueInput.value.trim());
                } catch (e) {
                    parameterizedData[keyInput.value.trim()] = valueInput.value.trim();
                }
            }
        });

        const interfaceId = document.getElementById('addTestCaseInterfaceId').value;
        const name = document.getElementById('testCaseName').value;
        const description = document.getElementById('testCaseDescription').value;
        const expectedStatusCode = document.getElementById('expectedStatusCode').value;

        ApiClient.post('/api/test_cases', {
            interface_id: parseInt(interfaceId),
            name: name,
            params: queryParams,
            path_params: pathParams,
            body_params: bodyParams,
            body: bodyContent,
            body_type: requestBodyType,
            headers: headers,
            expected_status: expectedStatusCode,
            expected_response: expectedResponse,
            pre_operations: preOperations ? preOperations.split(',').map(id => id.trim()) : [],
            post_operations: postOperations ? postOperations.split(',').map(id => id.trim()) : [],
            parameterized_data: parameterizedData,
            description: description,
            is_scene: 0
        }).then(data => {
            if (data.id) {
                alert('用例添加成功');
                closeModal('addTestCaseModal');
                this.resetForm();
                this.load();
            }
        }).catch(error => {
            console.error('Error adding test case:', error);
            alert('添加用例时出错: ' + error.message);
        });
    },

    resetForm() {
        document.getElementById('testCaseName').value = '';
        document.getElementById('testCaseParams').value = '{}';
        document.getElementById('testCaseBody').value = '{}';
        document.getElementById('testCaseHeaders').value = '{}';
        document.getElementById('testCaseExpected').value = '{}';
        document.getElementById('testCaseDescription').value = '';
    },

    edit(id) {
        const tc = AppState.currentTestCases.find(t => t.id === id);
        if (tc) {
            if (tc.is_scene) {
                // 场景用例编辑
                document.getElementById('sceneCaseName').value = tc.name;
                document.getElementById('sceneCaseDescription').value = tc.description || '';

                // 解析场景步骤
                AppState.sceneSteps = tc.scene_steps ? JSON.parse(tc.scene_steps) : [];
                this.renderSceneSteps();

                const saveBtn = document.querySelector('#addSceneCaseModal button:last-child');
                saveBtn.textContent = '更新场景用例';
                saveBtn.onclick = () => this.updateScene(id);
                showModal('addSceneCaseModal');
            } else {
                // 普通用例编辑
                document.getElementById('addTestCaseInterfaceId').value = tc.interface_id;
                document.getElementById('testCaseName').value = tc.name;
                document.getElementById('testCaseDescription').value = tc.description || '';

                // 填充Query参数
                const queryParamsContainer = document.getElementById('queryParamContainer');
                queryParamsContainer.innerHTML = '';
                const params = tc.params || {};
                if (Object.keys(params).length > 0) {
                    Object.keys(params).forEach(key => {
                        const paramRow = document.createElement('div');
                        paramRow.className = 'param-row';
                        paramRow.innerHTML = `
                            <input type="text" value="${key}" placeholder="参数名" class="param-name" style="width: 40%;">
                            <input type="text" value="${params[key]}" placeholder="参数值" class="param-value" style="width: 40%;">
                            <button type="button" onclick="removeParamRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                        `;
                        queryParamsContainer.appendChild(paramRow);
                    });
                } else {
                    const paramRow = document.createElement('div');
                    paramRow.className = 'param-row';
                    paramRow.innerHTML = `
                        <input type="text" placeholder="参数名" class="param-name" style="width: 40%;">
                        <input type="text" placeholder="参数值" class="param-value" style="width: 40%;">
                        <button type="button" onclick="removeParamRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                    `;
                    queryParamsContainer.appendChild(paramRow);
                }

                // 填充路径参数
                const pathParamsContainer = document.getElementById('pathParamContainer');
                pathParamsContainer.innerHTML = '';
                const pathParams = tc.path_params || {};
                if (Object.keys(pathParams).length > 0) {
                    Object.keys(pathParams).forEach(key => {
                        const paramRow = document.createElement('div');
                        paramRow.className = 'param-row';
                        paramRow.innerHTML = `
                            <input type="text" value="${key}" placeholder="参数名" class="param-name" style="width: 40%;">
                            <input type="text" value="${pathParams[key]}" placeholder="参数值" class="param-value" style="width: 40%;">
                            <button type="button" onclick="removeParamRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                        `;
                        pathParamsContainer.appendChild(paramRow);
                    });
                } else {
                    const paramRow = document.createElement('div');
                    paramRow.className = 'param-row';
                    paramRow.innerHTML = `
                        <input type="text" placeholder="参数名" class="param-name" style="width: 40%;">
                        <input type="text" placeholder="参数值" class="param-value" style="width: 40%;">
                        <button type="button" onclick="removeParamRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                    `;
                    pathParamsContainer.appendChild(paramRow);
                }

                // 填充Body参数
                const bodyParamsContainer = document.getElementById('bodyParamContainer');
                bodyParamsContainer.innerHTML = '';
                const bodyParams = tc.body_params || {};
                if (Object.keys(bodyParams).length > 0) {
                    Object.keys(bodyParams).forEach(key => {
                        const paramRow = document.createElement('div');
                        paramRow.className = 'param-row';
                        paramRow.innerHTML = `
                            <input type="text" value="${key}" placeholder="参数名" class="param-name" style="width: 40%;">
                            <input type="text" value="${bodyParams[key]}" placeholder="参数值" class="param-value" style="width: 40%;">
                            <button type="button" onclick="removeParamRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                        `;
                        bodyParamsContainer.appendChild(paramRow);
                    });
                } else {
                    const paramRow = document.createElement('div');
                    paramRow.className = 'param-row';
                    paramRow.innerHTML = `
                        <input type="text" placeholder="参数名" class="param-name" style="width: 40%;">
                        <input type="text" placeholder="参数值" class="param-value" style="width: 40%;">
                        <button type="button" onclick="removeParamRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                    `;
                    bodyParamsContainer.appendChild(paramRow);
                }

                // 填充请求头
                const headersContainer = document.getElementById('headersContainer');
                headersContainer.innerHTML = '';
                const headers = tc.headers ? (typeof tc.headers === 'string' ? JSON.parse(tc.headers) : tc.headers) : {};
                if (Object.keys(headers).length > 0) {
                    Object.keys(headers).forEach(key => {
                        const headerRow = document.createElement('div');
                        headerRow.className = 'header-row';
                        headerRow.innerHTML = `
                            <input type="text" value="${key}" placeholder="请求头名" class="header-name" style="width: 40%;">
                            <input type="text" value="${headers[key]}" placeholder="请求头值" class="header-value" style="width: 40%;">
                            <button type="button" onclick="removeHeaderRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                        `;
                        headersContainer.appendChild(headerRow);
                    });
                } else {
                    const headerRow = document.createElement('div');
                    headerRow.className = 'header-row';
                    headerRow.innerHTML = `
                        <input type="text" placeholder="请求头名" class="header-name" style="width: 40%;">
                        <input type="text" placeholder="请求头值" class="header-value" style="width: 40%;">
                        <button type="button" onclick="removeHeaderRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                    `;
                    headersContainer.appendChild(headerRow);
                }

                // 填充预期响应
                const expectedResponseContainer = document.getElementById('expectedResponseContainer');
                expectedResponseContainer.innerHTML = '';
                const expectedResponse = tc.expected_response || {};
                if (Object.keys(expectedResponse).length > 0) {
                    Object.keys(expectedResponse).forEach(key => {
                        const paramRow = document.createElement('div');
                        paramRow.className = 'param-row';
                        paramRow.innerHTML = `
                            <input type="text" value="${key}" placeholder="JSON路径" class="param-name" style="width: 40%;">
                            <input type="text" value="${expectedResponse[key]}" placeholder="期望值" class="param-value" style="width: 40%;">
                            <button type="button" onclick="removeExpectedResponseRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                        `;
                        expectedResponseContainer.appendChild(paramRow);
                    });
                } else {
                    const paramRow = document.createElement('div');
                    paramRow.className = 'param-row';
                    paramRow.innerHTML = `
                        <input type="text" placeholder="JSON路径" class="param-name" style="width: 40%;">
                        <input type="text" placeholder="期望值" class="param-value" style="width: 40%;">
                        <button type="button" onclick="removeExpectedResponseRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                    `;
                    expectedResponseContainer.appendChild(paramRow);
                }

                // 填充前置后置操作
                document.getElementById('preOperationIds').value = Array.isArray(tc.pre_operations) ? tc.pre_operations.join(',') : (tc.pre_operations || '');
                document.getElementById('postOperationIds').value = Array.isArray(tc.post_operations) ? tc.post_operations.join(',') : (tc.post_operations || '');

                // 填充参数化数据
                const parameterizedContainer = document.getElementById('parameterizedContainer');
                parameterizedContainer.innerHTML = '';
                const paramData = tc.parameterized_data || {};
                if (Object.keys(paramData).length > 0) {
                    Object.keys(paramData).forEach(key => {
                        const paramRow = document.createElement('div');
                        paramRow.className = 'param-row';
                        paramRow.innerHTML = `
                            <input type="text" value="${key}" placeholder="参数名" class="param-name" style="width: 30%;">
                            <textarea placeholder="参数值数组" class="param-array" style="width: 50%; height: 40px;">${JSON.stringify(paramData[key])}</textarea>
                            <button type="button" onclick="removeParameterizedRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                        `;
                        parameterizedContainer.appendChild(paramRow);
                    });
                } else {
                    const paramRow = document.createElement('div');
                    paramRow.className = 'param-row';
                    paramRow.innerHTML = `
                        <input type="text" placeholder="参数名" class="param-name" style="width: 30%;">
                        <textarea placeholder="参数值数组" class="param-array" style="width: 50%; height: 40px;"></textarea>
                        <button type="button" onclick="removeParameterizedRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                    `;
                    parameterizedContainer.appendChild(paramRow);
                }

                // 填充请求体类型和内容
                const bodyType = tc.body_type || 'json';
                document.getElementById('requestBodyType').value = bodyType;
                toggleRequestBodyFormat();

                if (bodyType === 'json') {
                    document.getElementById('testCaseJsonBody').value = typeof tc.body === 'object' ? JSON.stringify(tc.body, null, 2) : tc.body;
                } else if (bodyType === 'raw') {
                    document.getElementById('testCaseRawBody').value = tc.body || '';
                } else if (bodyType === 'form-data') {
                    const formDataContainer = document.getElementById('formDataParams');
                    formDataContainer.innerHTML = '';
                    const formData = typeof tc.body === 'object' ? tc.body : {};
                    if (Object.keys(formData).length > 0) {
                        Object.keys(formData).forEach(key => {
                            const paramRow = document.createElement('div');
                            paramRow.className = 'param-row';
                            paramRow.innerHTML = `
                                <input type="text" value="${key}" placeholder="参数名" class="param-name" style="width: 40%;">
                                <input type="text" value="${formData[key]}" placeholder="参数值" class="param-value" style="width: 40%;">
                                <button type="button" onclick="removeFormDataRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                            `;
                            formDataContainer.appendChild(paramRow);
                        });
                    } else {
                        const paramRow = document.createElement('div');
                        paramRow.className = 'param-row';
                        paramRow.innerHTML = `
                            <input type="text" placeholder="参数名" class="param-name" style="width: 40%;">
                            <input type="text" placeholder="参数值" class="param-value" style="width: 40%;">
                            <button type="button" onclick="removeFormDataRow(this)" style="width: 15%; margin-left: 5%;">-</button>
                        `;
                        formDataContainer.appendChild(paramRow);
                    }
                }

                // 填充预期状态码
                document.getElementById('expectedStatusCode').value = tc.expected_status || '';

                // 更新编辑功能
                const modalTitle = document.querySelector('#addTestCaseModal h3');
                if (modalTitle) {
                    modalTitle.textContent = '编辑接口用例';
                }

                const buttons = document.querySelectorAll('#addTestCaseModal button');
                let targetButton = null;

                for (let i = buttons.length - 1; i >= 0; i--) {
                    const btn = buttons[i];
                    const isParamButton = btn.onclick && (
                        btn.onclick.toString().includes('addQueryParamRow') ||
                        btn.onclick.toString().includes('addPathParamRow') ||
                        btn.onclick.toString().includes('addBodyParamRow') ||
                        btn.onclick.toString().includes('addHeaderRow') ||
                        btn.onclick.toString().includes('addFormDataRow') ||
                        btn.onclick.toString().includes('addExpectedResponseRow') ||
                        btn.onclick.toString().includes('addParameterizedRow') ||
                        btn.onclick.toString().includes('removeParamRow') ||
                        btn.onclick.toString().includes('removeHeaderRow') ||
                        btn.onclick.toString().includes('removeExpectedResponseRow') ||
                        btn.onclick.toString().includes('removeParameterizedRow')
                    );

                    if (!isParamButton && btn.textContent.trim() !== '-' && btn.textContent.trim() !== '+') {
                        targetButton = btn;
                        break;
                    }
                }

                if (targetButton) {
                    targetButton.textContent = '更新用例';
                    targetButton.onclick = () => this.update(id);
                }

                showModal('addTestCaseModal');
            }
        }
    },

    update(id) {
        // 收集新参数配置的数据
        const queryParams = {};
        document.querySelectorAll('#queryParamContainer .param-row').forEach(row => {
            const keyInput = row.querySelector('.param-name');
            const valueInput = row.querySelector('.param-value');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                queryParams[keyInput.value.trim()] = valueInput.value.trim();
            }
        });

        const pathParams = {};
        document.querySelectorAll('#pathParamContainer .param-row').forEach(row => {
            const keyInput = row.querySelector('.param-name');
            const valueInput = row.querySelector('.param-value');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                pathParams[keyInput.value.trim()] = valueInput.value.trim();
            }
        });

        const bodyParams = {};
        document.querySelectorAll('#bodyParamContainer .param-row').forEach(row => {
            const keyInput = row.querySelector('.param-name');
            const valueInput = row.querySelector('.param-value');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                bodyParams[keyInput.value.trim()] = valueInput.value.trim();
            }
        });

        const headers = {};
        document.querySelectorAll('#headersContainer .header-row').forEach(row => {
            const keyInput = row.querySelector('.header-name');
            const valueInput = row.querySelector('.header-value');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                headers[keyInput.value.trim()] = valueInput.value.trim();
            }
        });

        const expectedResponse = {};
        document.querySelectorAll('#expectedResponseContainer .param-row').forEach(row => {
            const keyInput = row.querySelector('.param-name');
            const valueInput = row.querySelector('.param-value');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                expectedResponse[keyInput.value.trim()] = valueInput.value.trim();
            }
        });

        const preOperations = document.getElementById('preOperationIds').value;
        const postOperations = document.getElementById('postOperationIds').value;

        // 获取请求体类型和内容
        const requestBodyType = document.getElementById('requestBodyType').value;
        let bodyContent = {};
        switch (requestBodyType) {
            case 'json':
                const jsonBody = document.getElementById('testCaseJsonBody').value;
                try {
                    bodyContent = jsonBody ? JSON.parse(jsonBody) : {};
                } catch (e) {
                    alert('JSON格式错误: ' + e.message);
                    return;
                }
                break;
            case 'raw':
                bodyContent = document.getElementById('testCaseRawBody').value;
                break;
            case 'form-data':
                const formDataParams = {};
                document.querySelectorAll('#formDataParams .param-row').forEach(row => {
                    const keyInput = row.querySelector('.param-name');
                    const valueInput = row.querySelector('.param-value');
                    if (keyInput && valueInput && keyInput.value.trim() !== '') {
                        formDataParams[keyInput.value.trim()] = valueInput.value.trim();
                    }
                });
                bodyContent = formDataParams;
                break;
            default:
                bodyContent = {};
        }

        // 收集参数化数据
        const parameterizedData = {};
        document.querySelectorAll('#parameterizedContainer .param-row').forEach(row => {
            const keyInput = row.querySelector('.param-name');
            const valueInput = row.querySelector('.param-array');
            if (keyInput && valueInput && keyInput.value.trim() !== '') {
                try {
                    parameterizedData[keyInput.value.trim()] = JSON.parse(valueInput.value.trim());
                } catch (e) {
                    parameterizedData[keyInput.value.trim()] = valueInput.value.trim();
                }
            }
        });

        const interfaceId = document.getElementById('addTestCaseInterfaceId').value;
        const name = document.getElementById('testCaseName').value;
        const description = document.getElementById('testCaseDescription').value;
        const expectedStatusCode = document.getElementById('expectedStatusCode').value;

        ApiClient.put(`/api/test_cases/${id}`, {
            interface_id: parseInt(interfaceId),
            name: name,
            params: queryParams,
            path_params: pathParams,
            body_params: bodyParams,
            body: bodyContent,
            body_type: requestBodyType,
            headers: headers,
            expected_status: expectedStatusCode,
            expected_response: expectedResponse,
            pre_operations: preOperations ? preOperations.split(',').map(id => id.trim()) : [],
            post_operations: postOperations ? postOperations.split(',').map(id => id.trim()) : [],
            parameterized_data: parameterizedData,
            description: description,
            is_scene: 0
        }).then(data => {
            if (data.message) {
                alert('用例更新成功');
                closeModal('addTestCaseModal');
                this.resetForm();
                const saveBtn = document.querySelector('#addTestCaseModal button');
                saveBtn.textContent = '保存用例';
                saveBtn.onclick = () => this.add();
                this.load();
            }
        }).catch(error => {
            console.error('Error updating test case:', error);
            alert('更新用例时出错: ' + error.message);
        });
    },

    delete(id) {
        if (confirm('确定要删除这个用例吗？')) {
            ApiClient.delete(`/api/test_cases/${id}`).then(data => {
                alert('用例删除成功');
                this.load();
            }).catch(error => console.error('Error deleting test case:', error));
        }
    },

    duplicate(id) {
        const testCase = AppState.currentTestCases.find(tc => tc.id == id);
        if (!testCase) {
            alert('找不到指定的测试用例');
            return;
        }

        // 创建一个新的用例对象，复制所有属性
        const newTestCase = JSON.parse(JSON.stringify(testCase));
        delete newTestCase.id;
        newTestCase.name = `${testCase.name} - 副本`;
        newTestCase.description = testCase.description ? `${testCase.description} (副本)` : '副本用例';

        // 填充表单并打开模态框
        document.getElementById('addTestCaseInterfaceId').value = testCase.interface_id;
        document.getElementById('testCaseName').value = newTestCase.name;
        document.getElementById('testCaseDescription').value = newTestCase.description;

        // 简化复制过程，仅填充基本字段
        // 填充Query参数
        const queryParamsContainer = document.getElementById('queryParamContainer');
        queryParamsContainer.innerHTML = '';
        const paramsObj = typeof testCase.params === 'string' ? JSON.parse(testCase.params || '{}') : testCase.params || {};
        if (Object.keys(paramsObj).length > 0) {
            Object.keys(paramsObj).forEach(key => {
                const paramRow = document.createElement('div');
                paramRow.className = 'param-row';
                paramRow.innerHTML = `
                    <input type="text" value="${key}" placeholder="参数名" class="param-name" style="width: 40%;">
                    <input type="text" value="${paramsObj[key]}" placeholder="参数值" class="param-value" style="width: 40%;">
                    <button type="button" onclick="addQueryParamRow(this)" style="width: 15%; margin-left: 5%;">+</button>
                `;
                queryParamsContainer.appendChild(paramRow);
            });
        } else {
            const paramRow = document.createElement('div');
            paramRow.className = 'param-row';
            paramRow.innerHTML = `
                <input type="text" placeholder="参数名" class="param-name" style="width: 40%;">
                <input type="text" placeholder="参数值" class="param-value" style="width: 40%;">
                <button type="button" onclick="addQueryParamRow(this)" style="width: 15%; margin-left: 5%;">+</button>
            `;
            queryParamsContainer.appendChild(paramRow);
        }

        // 填充请求头
        const headersContainer = document.getElementById('headersContainer');
        headersContainer.innerHTML = '';
        const headersObj = typeof testCase.headers === 'string' ? JSON.parse(testCase.headers || '{}') : testCase.headers || {};
        if (Object.keys(headersObj).length > 0) {
            Object.keys(headersObj).forEach(key => {
                const headerRow = document.createElement('div');
                headerRow.className = 'header-row';
                headerRow.innerHTML = `
                    <input type="text" value="${key}" placeholder="请求头名" class="header-name" style="width: 40%;">
                    <input type="text" value="${headersObj[key]}" placeholder="请求头值" class="header-value" style="width: 40%;">
                    <button type="button" onclick="addHeaderRow(this)" style="width: 15%; margin-left: 5%;">+</button>
                `;
                headersContainer.appendChild(headerRow);
            });
        } else {
            const headerRow = document.createElement('div');
            headerRow.className = 'header-row';
            headerRow.innerHTML = `
                <input type="text" placeholder="请求头名" class="header-name" style="width: 40%;">
                <input type="text" placeholder="请求头值" class="header-value" style="width: 40%;">
                <button type="button" onclick="addHeaderRow(this)" style="width: 15%; margin-left: 5%;">+</button>
            `;
            headersContainer.appendChild(headerRow);
        }

        // 设置请求体类型为JSON
        document.getElementById('requestBodyType').value = 'json';
        toggleRequestBodyFormat();

        // 填充JSON请求体内容
        const bodyObj = typeof testCase.body === 'string' ? JSON.parse(testCase.body || '{}') : testCase.body || {};
        document.getElementById('testCaseJsonBody').value = JSON.stringify(bodyObj, null, 2);

        // 清空其他请求体类型容器
        document.getElementById('formDataParams').innerHTML = '';
        document.getElementById('testCaseRawBody').value = '';

        // 更新模态框标题和按钮
        const modalTitle = document.querySelector('#addTestCaseModal h3');
        if (modalTitle) {
            modalTitle.textContent = '复制接口用例';
        }

        const buttons = document.querySelectorAll('#addTestCaseModal button');
        for (let i = buttons.length - 1; i >= 0; i--) {
            const btn = buttons[i];
            if (btn.textContent.trim() === '更新用例') {
                btn.textContent = '保存用例';
                btn.onclick = () => this.add();
                break;
            }
        }

        showModal('addTestCaseModal');
    },

    renderSceneSteps() {
        document.getElementById('sceneStepsContainer').innerHTML = '';
        AppState.sceneSteps.forEach((step, index) => {
            const stepDiv = document.createElement('div');
            stepDiv.className = 'scene-step draggable';
            stepDiv.innerHTML = `
                <div class="scene-step-content">
                    <div class="form-row">
                        <div class="form-group">
                            <label>步骤名称:</label>
                            <input type="text" class="step-name" value="${step.step_name || ''}" placeholder="例如：步骤1 - 用户登录">
                        </div>
                        <div class="form-group">
                            <label>选择用例:</label>
                            <select class="step-case-id">
                                <option value="">请选择用例</option>
                                ${AppState.currentTestCases.filter(tc => !tc.is_scene).map(tc => `
                                    <option value="${tc.id}" ${tc.id == step.case_id ? 'selected' : ''}>${tc.name}</option>
                                `).join('')}
                            </select>
                        </div>
                        <div class="form-group" style="display: flex; align-items: flex-end;">
                            <button type="button" onclick="TestCaseModule.toggleStepAdvanced(this)" class="secondary">高级配置</button>
                            <button type="button" onclick="TestCaseModule.removeSceneStep(this)" class="danger">删除</button>
                        </div>
                    </div>
                    
                    <div class="step-advanced-config" style="display: none; margin-top: 10px; padding: 10px; background: #f8f9fa; border-radius: 4px;">
                        <h5>参数提取配置</h5>
                        <div class="form-group">
                            <label>提取参数:</label>
                            <div class="param-extraction-container">
                                ${(step.params_to_extract && Array.isArray(step.params_to_extract) && step.params_to_extract.length > 0)
                                    ? step.params_to_extract.map(extraction => `
                                        <div class="param-extraction-row">
                                            <input type="text" class="param-name" value="${extraction.param_name || ''}" placeholder="参数名" style="width: 15%; margin-right: 5px; margin-top: 5px;">
                                            <select class="extraction-type" style="width: 15%; margin-right: 5px; margin-top: 5px;">
                                                <option value="jsonpath" ${extraction.type === 'jsonpath' ? 'selected' : ''}>JSONPath</option>
                                                <option value="xpath" ${extraction.type === 'xpath' ? 'selected' : ''}>XPath</option>
                                                <option value="regex" ${extraction.type === 'regex' ? 'selected' : ''}>正则表达式</option>
                                            </select>
                                            <input type="text" class="extraction-expression" value="${extraction.expression || ''}" placeholder="提取表达式" style="width: 40%; margin-right: 5px; margin-top: 5px;">
                                            <select class="source-type" style="width: 15%; margin-right: 5px; margin-top: 5px;">
                                                <option value="response_body" ${extraction.source === 'response_body' ? 'selected' : ''}>响应体</option>
                                                <option value="response_headers" ${extraction.source === 'response_headers' ? 'selected' : ''}>响应头</option>
                                                <option value="status_code" ${extraction.source === 'status_code' ? 'selected' : ''}>状态码</option>
                                            </select>
                                            <button type="button" onclick="removeParamExtractionRow(this)" class="danger" style="width: 10%; margin-top: 5px;">-</button>
                                        </div>
                                    `).join('')
                                    : `
                                        <div class="param-extraction-row">
                                            <input type="text" class="param-name" placeholder="参数名" style="width: 15%; margin-right: 5px; margin-top: 5px;">
                                            <select class="extraction-type" style="width: 15%; margin-right: 5px; margin-top: 5px;">
                                                <option value="jsonpath">JSONPath</option>
                                                <option value="xpath">XPath</option>
                                                <option value="regex">正则表达式</option>
                                            </select>
                                            <input type="text" class="extraction-expression" placeholder="提取表达式" style="width: 40%; margin-right: 5px; margin-top: 5px;">
                                            <select class="source-type" style="width: 15%; margin-right: 5px; margin-top: 5px;">
                                                <option value="response_body">响应体</option>
                                                <option value="response_headers">响应头</option>
                                                <option value="status_code">状态码</option>
                                            </select>
                                            <button type="button" onclick="addParamExtractionRow(this)" class="secondary" style="width: 10%;">+</button>
                                        </div>
                                    `
                                }
                            </div>
                        </div>
                        
                        <h5 style="margin-top: 15px;">参数替换配置</h5>
                        <div class="form-group">
                            <label>替换参数:</label>
                            <div class="param-replacement-container">
                                ${(step.params_to_replace && Array.isArray(step.params_to_replace) && step.params_to_replace.length > 0)
                                    ? step.params_to_replace.map(replacement => `
                                        <div class="param-replacement-row">
                                            <input type="text" class="target-param" value="${replacement.param_name || ''}" placeholder="目标参数名" style="width: 20%; margin-right: 5px; margin-top: 5px;">
                                            <select class="target-field" style="width: 20%; margin-right: 5px; margin-top: 5px;">
                                                <option value="body" ${replacement.target_field === 'body' ? 'selected' : ''}>请求体</option>
                                                <option value="params" ${replacement.target_field === 'params' ? 'selected' : ''}>URL参数</option>
                                                <option value="headers" ${replacement.target_field === 'headers' ? 'selected' : ''}>请求头</option>
                                                <option value="interface_url" ${replacement.target_field === 'interface_url' ? 'selected' : ''}>接口URL</option>
                                            </select>
                                            <input type="text" class="source-param" value="${replacement.extracted_param_name || ''}" placeholder="提取参数名" style="width: 35%; margin-right: 5px; margin-top: 5px;">
                                            <button type="button" onclick="removeParamReplacementRow(this)" class="danger" style="width: 15%; margin-top: 5px;">-</button>
                                        </div>
                                    `).join('')
                                    : `
                                        <div class="param-replacement-row">
                                            <input type="text" class="target-param" placeholder="目标参数名" style="width: 20%; margin-right: 5px; margin-top: 5px;">
                                            <select class="target-field" style="width: 20%; margin-right: 5px; margin-top: 5px;">
                                                <option value="body">请求体</option>
                                                <option value="params">URL参数</option>
                                                <option value="headers">请求头</option>
                                                <option value="interface_url">接口URL</option>
                                            </select>
                                            <input type="text" class="source-param" placeholder="提取参数名" style="width: 35%; margin-right: 5px; margin-top: 5px;">
                                            <button type="button" onclick="addParamReplacementRow(this)" class="secondary" style="width: 15%; margin-top: 5px;">+</button>
                                        </div>
                                    `
                                }
                            </div>
                        </div>
                    </div>
                </div>
            `;
            document.getElementById('sceneStepsContainer').appendChild(stepDiv);
        });
    },

    toggleStepAdvanced(button) {
        const stepDiv = button.closest('.scene-step');
        const advancedConfig = stepDiv.querySelector('.step-advanced-config');

        if (advancedConfig.style.display === 'none' || advancedConfig.style.display === '') {
            advancedConfig.style.display = 'block';
            button.textContent = '基础配置';
        } else {
            advancedConfig.style.display = 'none';
            button.textContent = '高级配置';
        }
    },

    removeSceneStep(button) {
        button.closest('.scene-step').remove();
    },

    updateScene(id) {
        const name = document.getElementById('sceneCaseName').value;
        const description = document.getElementById('sceneCaseDescription').value;

        // 收集场景步骤
        const steps = [];
        document.querySelectorAll('#sceneStepsContainer .scene-step').forEach(stepDiv => {
            const stepName = stepDiv.querySelector('.step-name').value;
            const caseId = stepDiv.querySelector('.step-case-id').value;

            if (caseId) {
                // 收集参数提取配置
                const paramsToExtract = [];
                const extractionRows = stepDiv.querySelectorAll('.param-extraction-row');
                extractionRows.forEach(row => {
                    const paramName = row.querySelector('.param-name').value;
                    const extractionType = row.querySelector('.extraction-type').value;
                    const expression = row.querySelector('.extraction-expression').value;
                    const source = row.querySelector('.source-type').value;

                    if (paramName && expression) {
                        paramsToExtract.push({
                            param_name: paramName,
                            type: extractionType,
                            expression: expression,
                            source: source
                        });
                    }
                });

                // 收集参数替换配置
                const paramsToReplace = [];
                const replacementRows = stepDiv.querySelectorAll('.param-replacement-row');
                replacementRows.forEach(row => {
                    const targetParam = row.querySelector('.target-param').value;
                    const targetField = row.querySelector('.target-field').value;
                    const sourceParam = row.querySelector('.source-param').value;

                    if (targetParam && sourceParam) {
                        paramsToReplace.push({
                            param_name: targetParam,
                            target_field: targetField,
                            extracted_param_name: sourceParam
                        });
                    }
                });

                const step = {
                    step_name: stepName || `步骤${steps.length + 1}`,
                    case_id: parseInt(caseId)
                };

                if (paramsToExtract.length > 0) {
                    step.params_to_extract = paramsToExtract;
                }

                if (paramsToReplace.length > 0) {
                    step.params_to_replace = paramsToReplace;
                }

                steps.push(step);
            }
        });

        ApiClient.put(`/api/test_cases/${id}`, {
            name: name,
            description: description,
            is_scene: 1,
            scene_steps: steps
        }).then(data => {
            if (data.message) {
                alert('场景用例更新成功');
                closeModal('addSceneCaseModal');
                this.resetSceneForm();
                const saveBtn = document.querySelector('#addSceneCaseModal button:last-child');
                saveBtn.textContent = '保存场景用例';
                saveBtn.onclick = () => this.addScene();
                this.load();
            }
        }).catch(error => console.error('Error updating scene test case:', error));
    },

    resetSceneForm() {
        document.getElementById('sceneCaseName').value = '';
        document.getElementById('sceneCaseDescription').value = '';
        document.getElementById('sceneStepsContainer').innerHTML = '';
        AppState.sceneSteps = [];
    },

    addScene() {
        const name = document.getElementById('sceneCaseName').value;
        const description = document.getElementById('sceneCaseDescription').value;

        // 收集场景步骤
        const steps = [];
        document.querySelectorAll('#sceneStepsContainer .scene-step').forEach(stepDiv => {
            const stepName = stepDiv.querySelector('.step-name').value;
            const caseId = stepDiv.querySelector('.step-case-id').value;

            if (caseId) {
                // 收集参数提取配置
                const paramsToExtract = [];
                const extractionRows = stepDiv.querySelectorAll('.param-extraction-row');
                extractionRows.forEach(row => {
                    const paramName = row.querySelector('.param-name').value;
                    const extractionType = row.querySelector('.extraction-type').value;
                    const expression = row.querySelector('.extraction-expression').value;
                    const source = row.querySelector('.source-type').value;

                    if (paramName && expression) {
                        paramsToExtract.push({
                            param_name: paramName,
                            type: extractionType,
                            expression: expression,
                            source: source
                        });
                    }
                });

                // 收集参数替换配置
                const paramsToReplace = [];
                const replacementRows = stepDiv.querySelectorAll('.param-replacement-row');
                replacementRows.forEach(row => {
                    const targetParam = row.querySelector('.target-param').value;
                    const targetField = row.querySelector('.target-field').value;
                    const sourceParam = row.querySelector('.source-param').value;

                    if (targetParam && sourceParam) {
                        paramsToReplace.push({
                            param_name: targetParam,
                            target_field: targetField,
                            extracted_param_name: sourceParam
                        });
                    }
                });

                const step = {
                    step_name: stepName || `步骤${steps.length + 1}`,
                    case_id: parseInt(caseId)
                };

                if (paramsToExtract.length > 0) {
                    step.params_to_extract = paramsToExtract;
                }

                if (paramsToReplace.length > 0) {
                    step.params_to_replace = paramsToReplace;
                }

                steps.push(step);
            }
        });

        ApiClient.post('/api/test_cases', {
            name: name,
            description: description,
            is_scene: 1,
            scene_steps: steps
        }).then(data => {
            if (data.id) {
                alert('场景用例添加成功');
                closeModal('addSceneCaseModal');
                this.resetSceneForm();
                this.load();
            }
        }).catch(error => console.error('Error adding scene test case:', error));
    }
};

// 测试执行模块
const ExecutionModule = {
    load() {
        ApiClient.get('/api/projects').then(data => {
            AppState.currentProjects = data;
            const select = document.getElementById('executionProject');
            if (select) {
                select.innerHTML = '<option value="">请选择项目</option>';
                data.forEach(proj => {
                    const option = document.createElement('option');
                    option.value = proj.id;
                    option.textContent = proj.name;
                    select.appendChild(option);
                });
            }
        }).catch(error => console.error('Error loading projects for execution:', error));
    },

    loadEnvironmentsByProject() {
        const projectId = document.getElementById('executionProject').value;
        let url = '/api/environments';
        if (projectId) {
            url += `?project_id=${projectId}`;
        }

        ApiClient.get(url).then(data => {
            const select = document.getElementById('executionEnvironment');
            if (select) {
                select.innerHTML = '<option value="">请选择环境</option>';
                data.forEach(env => {
                    const option = document.createElement('option');
                    option.value = env.id;
                    option.textContent = env.name;
                    select.appendChild(option);
                });
            }
        }).catch(error => console.error('Error loading environments by project:', error));
    },

    loadTestCasesByProject() {
        const projectId = document.getElementById('executionProject').value;
        let url = '/api/test_cases';

        if (projectId) {
            // 获取该项目下的所有接口，然后获取相关用例
            ApiClient.get(`/api/interfaces?project_id=${projectId}`).then(interfaces => {
                if (interfaces && interfaces.length > 0) {
                    const interfaceIds = interfaces.map(iface => iface.id);
                    return ApiClient.get('/api/test_cases').then(allTestCases => {
                        // 筛选属于当前项目接口的用例
                        const projectTestCases = allTestCases.filter(tc =>
                            interfaceIds.includes(tc.interface_id)
                        );

                        const select = document.getElementById('executionTestCase');
                        if (select) {
                            select.innerHTML = '<option value="">请选择用例</option>';
                            projectTestCases.forEach(tc => {
                                const option = document.createElement('option');
                                option.value = tc.id;
                                option.textContent = `${tc.name} (${tc.is_scene ? '场景' : '接口'})`;
                                select.appendChild(option);
                            });
                        }

                        AppState.currentTestCases = allTestCases;
                    });
                } else {
                    // 如果项目下没有接口，清空用例选择
                    const select = document.getElementById('executionTestCase');
                    if (select) {
                        select.innerHTML = '<option value="">该项目下无用例</option>';
                    }
                    AppState.currentTestCases = [];
                }
            }).catch(error => console.error('Error filtering test cases by project:', error));
        } else {
            // 如果没有选择项目，加载所有用例
            ApiClient.get('/api/test_cases').then(data => {
                AppState.currentTestCases = data;
                const select = document.getElementById('executionTestCase');
                if (select) {
                    select.innerHTML = '<option value="">请选择用例</option>';
                    data.forEach(tc => {
                        const option = document.createElement('option');
                        option.value = tc.id;
                        option.textContent = `${tc.name} (${tc.is_scene ? '场景' : '接口'})`;
                        select.appendChild(option);
                    });
                }
            }).catch(error => console.error('Error loading all test cases:', error));
        }
    },

    showTestCaseDetails() {
        const caseId = document.getElementById('executionTestCase').value;
        if (!caseId) {
            const detailsDiv = document.getElementById('testCaseDetails');
            if (detailsDiv) detailsDiv.innerHTML = '';
            return;
        }

        const testCase = AppState.currentTestCases.find(tc => tc.id == caseId);
        if (testCase && document.getElementById('testCaseDetails')) {
            let detailsHtml = `
                <h4>用例详情</h4>
                <p><strong>名称:</strong> ${testCase.name}</p>
                <p><strong>类型:</strong> ${testCase.is_scene ? '场景用例' : '接口用例'}</p>
                <p><strong>描述:</strong> ${testCase.description || '无'}</p>
            `;

            if (testCase.is_scene) {
                // 显示场景步骤
                const steps = testCase.scene_steps ? JSON.parse(testCase.scene_steps) : [];
                detailsHtml += `
                    <h5>场景步骤:</h5>
                    <ul>
                        ${steps.map(step => {
                            const stepCase = AppState.currentTestCases.find(tc => tc.id == step.case_id);
                            return `<li>${step.step_name || '未命名步骤'}: ${stepCase ? stepCase.name : '未选择用例'}</li>`;
                        }).join('')}
                    </ul>
                `;
            } else {
                // 显示接口用例详情
                const iface = AppState.currentInterfaces.find(i => i.id == testCase.interface_id);
                if (iface) {
                    detailsHtml += `
                        <p><strong>所属接口:</strong> ${iface.name} (${iface.method} ${iface.url})</p>
                        <p><strong>请求参数:</strong> <pre>${JSON.stringify(JSON.parse(testCase.params || '{}'), null, 2)}</pre></p>
                        <p><strong>请求体:</strong> <pre>${JSON.stringify(JSON.parse(testCase.body || '{}'), null, 2)}</pre></p>
                    `;
                }
            }

            document.getElementById('testCaseDetails').innerHTML = detailsHtml;
        }
    },

    executeSingleTest() {
        const caseId = document.getElementById('executionTestCase').value;
        const envId = document.getElementById('executionEnvironment').value;

        if (!caseId || !envId) {
            alert('请先选择用例和环境');
            return;
        }

        ApiClient.post('/api/execute_test', {
            case_id: parseInt(caseId),
            env_id: parseInt(envId)
        }).then(data => {
            this.displayExecutionResult(data);
        }).catch(error => {
            console.error('Error executing test:', error);
            const resultDiv = document.getElementById('executionResult');
            if (resultDiv) {
                resultDiv.innerHTML = `
                    <div class="test-result fail">
                        <h4>执行失败</h4>
                        <p>错误信息: ${error.message}</p>
                    </div>
                `;
            }
        });
    },

    displayExecutionResult(result) {
        let resultHtml = '';
        const resultDiv = document.getElementById('executionResult');

        if (!resultDiv) return;

        if (result.status === 'PASS') {
            resultHtml = `
                <div class="test-result pass">
                    <h4>✅ 测试通过</h4>
            `;
        } else {
            resultHtml = `
                <div class="test-result fail">
                    <h4>❌ 测试失败</h4>
            `;
        }

        if (result.step_results) {
            // 场景测试结果
            resultHtml += `<p><strong>整体状态:</strong> ${result.status}</p>`;

            // 显示最终提取的参数
            if (result.final_extracted_params && Object.keys(result.final_extracted_params).length > 0) {
                resultHtml += '<h5>提取的参数:</h5>';
                resultHtml += '<div class="extracted-params"><ul>';
                for (const [key, value] of Object.entries(result.final_extracted_params)) {
                    resultHtml += `<li><strong>${key}:</strong> ${value}</li>`;
                }
                resultHtml += '</ul></div>';
            }

            resultHtml += '<h5>步骤详情:</h5>';
            result.step_results.forEach(step => {
                resultHtml += `
                    <div style="margin: 10px 0; padding: 10px; border-left: 3px solid ${step.result.status === 'PASS' ? '#28a745' : '#dc3545'};">
                        <p><strong>${step.step}:</strong> ${step.result.status}</p>
                        ${step.extracted_params && Object.keys(step.extracted_params).length > 0 ? `
                            <div class="step-extracted-params">
                                <details>
                                    <summary>提取的参数</summary>
                                    <ul>
                                        ${Object.entries(step.extracted_params).map(([key, value]) => `<li><strong>${key}:</strong> ${value}</li>`).join('')}
                                    </ul>
                                </details>
                            </div>
                        ` : ''}
                        ${step.result.response ? `
                            <div class="response-preview">
                                <details>
                                    <summary>响应详情</summary>
                                    <pre>${JSON.stringify(step.result.response, null, 2)}</pre>
                                </details>
                            </div>
                        ` : ''}
                    </div>
                `;
            });
        } else {
            // 单个测试结果
            resultHtml += `
                <p><strong>状态:</strong> ${result.status}</p>
                ${result.response ? `
                    <div class="response-preview">
                        <details>
                            <summary>响应详情</summary>
                            <pre>${JSON.stringify(result.response, null, 2)}</pre>
                        </details>
                    </div>
                ` : ''}
                ${result.message ? `<p><strong>消息:</strong> ${result.message}</p>` : ''}
            `;
        }

        resultHtml += '</div>';
        resultDiv.innerHTML = resultHtml;
    }
};

// 测试报告模块
const ReportModule = {
    loadTestCasesForReport() {
        ApiClient.get('/api/test_cases').then(data => {
            AppState.currentTestCases = data;
            const select = document.getElementById('reportTestCase');
            if (select) {
                select.innerHTML = '<option value="">请选择用例</option>';
                data.forEach(tc => {
                    const option = document.createElement('option');
                    option.value = tc.id;
                    option.textContent = `${tc.name} (${tc.is_scene ? '场景' : '接口'})`;
                    select.appendChild(option);
                });
            }
        }).catch(error => console.error('Error loading test cases for report:', error));
    },

    loadTestRecords() {
        const caseId = document.getElementById('reportTestCase')?.value;
        let url = '/api/test_report';
        if (caseId) {
            url += `?case_id=${caseId}`;
        }

        ApiClient.get(url).then(data => {
            const report = data;
            AppState.currentTestRecords = report.details;
            const container = document.getElementById('testRecordsList');

            if (container) {
                if (report.details.length === 0) {
                    container.innerHTML = '<p>暂无测试记录</p>';
                    return;
                }

                // 统计信息
                const summary = report.summary;

                container.innerHTML = `
                    <div style="margin-bottom: 20px; padding: 15px; background: #e9ecef; border-radius: 4px;">
                        <h4>测试统计</h4>
                        <p><strong>总计:</strong> ${summary.total} | <span class="success">通过: ${summary.passed}</span> | <span class="error">失败: ${summary.failed}</span> | 
                        <strong>通过率:</strong> ${summary.pass_rate}%</p>
                    </div>
                    
                    <h3>测试记录列表</h3>
                    <table>
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>用例名称</th>
                                <th>执行时间</th>
                                <th>状态</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${report.details.map(record => {
                                const testCase = AppState.currentTestCases.find(tc => tc.id == record.case_id);
                                return `
                                    <tr>
                                        <td>${record.id}</td>
                                        <td>${testCase ? testCase.name : '未知用例'}</td>
                                        <td>${record.execution_time}</td>
                                        <td class="${record.status === 'PASS' ? 'success' : 'error'}">${record.status}</td>
                                        <td>
                                            <button class="secondary" onclick="ReportModule.viewTestRecord(${record.id})">查看详情</button>
                                            <button class="secondary" onclick="ReportModule.exportTestRecord(${record.id})">导出</button>
                                        </td>
                                    </tr>
                                `;
                            }).join('')}
                        </tbody>
                    </table>
                    
                    <div style="margin-top: 20px;">
                        <button onclick="ReportModule.exportTestReport()">导出JSON报告</button>
                        <button onclick="ReportModule.generateHtmlReport()" style="margin-left: 10px;">生成HTML报告</button>
                        <button onclick="ReportModule.generatePdfReport()" style="margin-left: 10px;">生成PDF报告</button>
                    </div>
                `;
            }
        }).catch(error => console.error('Error loading test report:', error));
    },

    viewTestRecord(recordId) {
        ApiClient.get(`/api/test_records/${recordId}`).then(record => {
            let detailsHtml = `
                <h4>测试记录详情 - #${record.id}</h4>
                <p><strong>执行时间:</strong> ${record.execution_time}</p>
                <p><strong>状态:</strong> <span class="${record.status === 'PASS' ? 'success' : 'error'}">${record.status}</span></p>
            `;

            if (record.execution_details) {
                const details = typeof record.execution_details === 'string' ?
                    JSON.parse(record.execution_details) : record.execution_details;

                if (details.request && details.response) {
                    // 单接口测试详情
                    detailsHtml += `
                        <h5>请求详情:</h5>
                        <pre>${JSON.stringify(details.request, null, 2)}</pre>
                        
                        <h5>响应详情:</h5>
                        <pre>${JSON.stringify(details.response, null, 2)}</pre>
                        
                        <h5>预期结果:</h5>
                        <pre>${JSON.stringify(details.expected, null, 2)}</pre>
                    `;
                } else if (details.step_results) {
                    // 场景测试详情
                    detailsHtml += `
                        <h5>场景测试步骤详情:</h5>
                        <pre>${JSON.stringify(details, null, 2)}</pre>
                    `;
                }
            }

            // 创建并显示详情模态框
            const modal = document.createElement('div');
            modal.className = 'modal';
            modal.style.display = 'block';
            modal.innerHTML = `
                <div class="modal-content" style="width: 90%; max-width: 800px;">
                    <span class="close" onclick="this.parentElement.parentElement.style.display='none'" style="float: right; cursor: pointer;">&times;</span>
                    <div class="response-preview">
                        ${detailsHtml}
                    </div>
                </div>
            `;
            document.body.appendChild(modal);

            // 点击外部关闭
            modal.onclick = function (event) {
                if (event.target === modal) {
                    modal.remove();
                }
            };
        }).catch(error => console.error('Error loading test record:', error));
    },

    exportTestRecord(recordId) {
        ApiClient.get(`/api/test_records/${recordId}`).then(record => {
            const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(record, null, 2));
            const downloadAnchorNode = document.createElement('a');
            downloadAnchorNode.setAttribute("href", dataStr);
            downloadAnchorNode.setAttribute("download", `test_record_${recordId}.json`);
            document.body.appendChild(downloadAnchorNode);
            downloadAnchorNode.click();
            downloadAnchorNode.remove();
        }).catch(error => console.error('Error exporting test record:', error));
    },

    exportTestReport() {
        const caseId = document.getElementById('reportTestCase')?.value;
        let url = '/api/test_report';
        if (caseId) {
            url += `?case_id=${caseId}`;
        }

        ApiClient.get(url).then(report => {
            const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(report, null, 2));
            const downloadAnchorNode = document.createElement('a');
            downloadAnchorNode.setAttribute("href", dataStr);
            downloadAnchorNode.setAttribute("download", `test_report_${caseId || 'all'}.json`);
            document.body.appendChild(downloadAnchorNode);
            downloadAnchorNode.click();
            downloadAnchorNode.remove();
        }).catch(error => console.error('Error exporting test report:', error));
    },

    generateHtmlReport() {
        const caseId = document.getElementById('reportTestCase')?.value;
        let url = '/api/report/html';
        if (caseId) {
            url += `?case_id=${caseId}`;
        }

        // 在新窗口中打开HTML报告
        window.open(url, '_blank');
    },

    generatePdfReport() {
        const caseId = document.getElementById('reportTestCase')?.value;
        let url = '/api/report/pdf_data';
        if (caseId) {
            url += `?case_id=${caseId}`;
        }

        fetch(url).then(response => response.text()).then(htmlContent => {
            // 使用jsPDF将HTML转换为PDF
            if (typeof window.jsPDF !== 'undefined') {
                if (typeof window.html2pdf !== 'undefined') {
                    const element = document.createElement('div');
                    element.innerHTML = htmlContent;
                    document.body.appendChild(element);

                    const opt = {
                        margin: 1,
                        filename: `test_report_${caseId || 'all'}.pdf`,
                        image: {type: 'jpeg', quality: 0.98},
                        html2canvas: {scale: 2},
                        jsPDF: {unit: 'in', format: 'letter', orientation: 'portrait'}
                    };

                    html2pdf().set(opt).from(element).save().then(() => {
                        document.body.removeChild(element);
                    });
                } else {
                    alert('HTML转PDF功能需要额外的库支持，将在新窗口中显示PDF格式的HTML内容以供打印。');
                    const newWindow = window.open('', '_blank');
                    newWindow.document.write(htmlContent);
                    newWindow.document.close();
                }
            } else {
                alert('PDF生成需要额外的库支持，将在新窗口中显示报告内容以供打印。');
                const newWindow = window.open('', '_blank');
                newWindow.document.write(`
                    <!DOCTYPE html>
                    <html>
                    <head>
                        <title>测试报告</title>
                        <style>
                            body { font-family: Arial, sans-serif; margin: 20px; }
                            @media print {
                                body { -webkit-print-color-adjust: exact; color-adjust: exact; }
                            }
                        </style>
                    </head>
                    <body>${htmlContent}</body>
                    </html>
                `);
                newWindow.document.close();
            }
        }).catch(error => console.error('Error generating PDF report:', error));
    }
};

// UI控制模块
const UIController = {
    // 页面加载时初始化
    init() {
        document.addEventListener('DOMContentLoaded', () => {
            const path = window.location.pathname;
            const pageName = path.substring(1) || 'index';

            // 初始化当前页面的数据
            this.initializePageData(pageName);
        });
    },

    // 根据页面名称初始化数据
    initializePageData(pageName) {
        switch (pageName) {
            case 'environments':
                EnvironmentModule.load();
                ProjectModule.load();
                break;
            case 'projects':
                ProjectModule.load();
                break;
            case 'interfaces':
                InterfaceModule.load();
                ProjectModule.load();
                break;
            case 'testcases':
                TestCaseModule.load();
                InterfaceModule.load();
                InterfaceModule.updateInterfaceSelects();  // 为添加用例模态框填充接口下拉框
                ProjectModule.load();
                break;
            case 'testdata':
                // 加载测试数据相关
                break;
            case 'emailconfigs':
                // 加载邮箱配置相关
                break;
            case 'scheduledtasks':
                // 加载定时任务相关
                break;
            case 'execution':
                ExecutionModule.load();
                ProjectModule.load();
                // 初始化执行页面的项目选择事件监听器
                const executionProjectSelect = document.getElementById('executionProject');
                if (executionProjectSelect) {
                    executionProjectSelect.onchange = function () {
                        ExecutionModule.loadEnvironmentsByProject();
                        ExecutionModule.loadTestCasesByProject();
                    };
                }
                break;
            case 'reports':
                ReportModule.loadTestCasesForReport();
                ProjectModule.load();
                break;
            case '':
            case 'index':
                EnvironmentModule.load();
                ProjectModule.load();
                InterfaceModule.load();
                TestCaseModule.load();
                break;
        }
    },

    // 显示页面
    showPage(pageId) {
        // 隐藏所有页面
        document.querySelectorAll('.page').forEach(page => {
            page.classList.remove('active');
        });

        // 移除所有导航链接的激活状态
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });

        // 显示选中的页面
        const page = document.getElementById(pageId);
        if (page) {
            page.classList.add('active');
        }

        // 激活对应的导航链接
        document.querySelectorAll('.nav-link').forEach(link => {
            if (link.getAttribute('onclick') && link.getAttribute('onclick').includes(pageId)) {
                link.classList.add('active');
            }
        });
    },

    // 模态框控制
    showModal(modalId) {
        document.getElementById(modalId).style.display = 'block';
    },

    closeModal(modalId) {
        document.getElementById(modalId).style.display = 'none';
    }
};

// 全局函数（需要在模块外部定义，以供HTML页面调用）
function addProject() {
    ProjectModule.add();
}

function editProject(id) {
    ProjectModule.edit(id);
}

function updateProject(id) {
    ProjectModule.update(id);
}

function deleteProject(id) {
    ProjectModule.delete(id);
}

function addEnvironment() {
    EnvironmentModule.add();
}

function editEnvironment(id) {
    EnvironmentModule.edit(id);
}

function updateEnvironment(id) {
    EnvironmentModule.update(id);
}

function deleteEnvironment(id) {
    EnvironmentModule.delete(id);
}

function addInterface() {
    InterfaceModule.add();
}

function editInterface(id) {
    InterfaceModule.edit(id);
}

function updateInterface(id) {
    InterfaceModule.update(id);
}

function deleteInterface(id) {
    InterfaceModule.delete(id);
}

function addTestCase() {
    TestCaseModule.add();
}

function editTestCase(id) {
    TestCaseModule.edit(id);
}

function updateTestCase(id) {
    TestCaseModule.update(id);
}

function deleteTestCase(id) {
    TestCaseModule.delete(id);
}

function addSceneTestCase() {
    TestCaseModule.addScene();
}

function updateSceneTestCase(id) {
    TestCaseModule.updateScene(id);
}

function duplicateTestCase(id) {
    TestCaseModule.duplicate(id);
}

function executeTestCase(caseId) {
    TestCaseModule.execute(caseId);
}

function executeTestCaseWithEnv(caseId) {
    TestCaseModule.executeWithEnv(caseId);
}

function viewTestCaseResult(caseId) {
    TestCaseModule.viewResult(caseId);
}

// UI控制函数
function showModal(modalId) {
    UIController.showModal(modalId);
}

function closeModal(modalId) {
    UIController.closeModal(modalId);
}

function goToPage(page, loadFunction) {
    Utils.goToPage(page, loadFunction);
}

// 用于动态添加/删除表单行的函数
function addHeaderRow(button) {
    const container = button.closest('.header-row').parentElement;
    const newRow = document.createElement('div');
    newRow.className = 'param-row';
    newRow.innerHTML = `
        <input type="text" placeholder="请求头名" class="header-name" style="width: 40%;">
        <input type="text" placeholder="请求头值" class="header-value" style="width: 40%;">
        <button type="button" class="delete-row-btn" onclick="removeRow(this)">-</button>
    `;
    container.appendChild(newRow);
}

function addQueryParamRow(button) {
    const container = button.closest('.param-row').parentElement;
    const newRow = document.createElement('div');
    newRow.className = 'param-row';
    newRow.innerHTML = `
        <input type="text" placeholder="参数名" class="param-name" style="width: 40%;">
        <input type="text" placeholder="参数值" class="param-value" style="width: 40%;">
        <button type="button" class="delete-row-btn" onclick="removeRow(this)">-</button>
    `;
    container.appendChild(newRow);
}

function addPathParamRow(button) {
    const container = button.closest('.param-row').parentElement;
    const newRow = document.createElement('div');
    newRow.className = 'param-row';
    newRow.innerHTML = `
        <input type="text" placeholder="参数名" class="param-name" style="width: 40%;">
        <input type="text" placeholder="参数值" class="param-value" style="width: 40%;">
        <button type="button" class="delete-row-btn" onclick="removeRow(this)">-</button>
    `;
    container.appendChild(newRow);
}

function addBodyParamRow(button) {
    const container = button.closest('.param-row').parentElement;
    const newRow = document.createElement('div');
    newRow.className = 'param-row';
    newRow.innerHTML = `
        <input type="text" placeholder="参数名" class="param-name" style="width: 40%;">
        <input type="text" placeholder="参数值" class="param-value" style="width: 40%;">
        <button type="button" class="delete-row-btn" onclick="removeRow(this)">-</button>
    `;
    container.appendChild(newRow);
}

function addFormDataRow(button) {
    const container = button.closest('.param-row').parentElement;
    const newRow = document.createElement('div');
    newRow.className = 'param-row';
    newRow.innerHTML = `
        <input type="text" placeholder="参数名" class="param-name" style="width: 40%;">
        <input type="text" placeholder="参数值" class="param-value" style="width: 40%;">
        <button type="button" class="delete-row-btn" onclick="removeRow(this)">-</button>
    `;
    container.appendChild(newRow);
}

function addExpectedResponseRow(button) {
    const container = button.closest('.param-row').parentElement;
    const newRow = document.createElement('div');
    newRow.className = 'param-row';
    newRow.innerHTML = `
        <input type="text" placeholder="JSON路径" class="param-name" style="width: 40%;">
        <input type="text" placeholder="期望值" class="param-value" style="width: 40%;">
        <button type="button" class="delete-row-btn" onclick="removeRow(this)">-</button>
    `;
    container.appendChild(newRow);
}

function addParameterizedRow(button) {
    const container = button.closest('.param-row').parentElement;
    const newRow = document.createElement('div');
    newRow.className = 'param-row';
    newRow.innerHTML = `
        <input type="text" placeholder="参数名" class="param-name" style="width: 30%;">
        <textarea placeholder="参数值数组" class="param-array" style="width: 50%; height: 40px;"></textarea>
        <button type="button" class="delete-row-btn" onclick="removeRow(this)">-</button>
    `;
    container.appendChild(newRow);
}

function removeRow(button) {
    const row = button.closest('.param-row');
    if (row.parentElement.children.length > 1) {
        row.remove();
    } else {
        alert('至少需要保留一行');
    }
}

function removeParamExtractionRow(button) {
    const row = button.closest('.param-extraction-row');
    if (row.parentElement.children.length > 1) {
        row.remove();
    } else {
        alert('至少需要保留一行');
    }
}

function removeParamReplacementRow(button) {
    const row = button.closest('.param-replacement-row');
    if (row.parentElement.children.length > 1) {
        row.remove();
    } else {
        alert('至少需要保留一行');
    }
}

function removeHeaderRow(button) {
    const row = button.closest('.header-row');
    if (row.parentElement.children.length > 1) {
        row.remove();
    } else {
        alert('至少需要保留一行');
    }
}

function removeExpectedResponseRow(button) {
    const row = button.closest('.param-row');
    if (row.parentElement.children.length > 1) {
        row.remove();
    } else {
        alert('至少需要保留一行');
    }
}

function removeParameterizedRow(button) {
    const row = button.closest('.param-row');
    if (row.parentElement.children.length > 1) {
        row.remove();
    } else {
        alert('至少需要保留一行');
    }
}

function removeFormDataRow(button) {
    const row = button.closest('.param-row');
    if (row.parentElement.children.length > 1) {
        row.remove();
    } else {
        alert('至少需要保留一行');
    }
}

function toggleRequestBodyFormat() {
    const format = document.getElementById('requestBodyType').value;

    document.getElementById('jsonBodyContainer').style.display = 'none';
    document.getElementById('formDataContainer').style.display = 'none';
    document.getElementById('rawBodyContainer').style.display = 'none';

    if (format === 'json') {
        document.getElementById('jsonBodyContainer').style.display = 'block';
    } else if (format === 'form-data') {
        document.getElementById('formDataContainer').style.display = 'block';
    } else if (format === 'raw') {
        document.getElementById('rawBodyContainer').style.display = 'block';
    }
}

// 初始化应用
UIController.init();

// 点击模态框外部关闭
window.onclick = function (event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
    }
};