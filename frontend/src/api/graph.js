import service, { requestWithRetry } from './index'

function defaultTransformRequest() {
  const t = service.defaults.transformRequest
  return Array.isArray(t) ? [...t] : t ? [t] : []
}

/**
 * Generate ontology (upload documents + simulation brief).
 * The shared axios instance sets Content-Type: application/json by default; that makes
 * axios stringify FormData. Strip JSON content-type first, then run default transforms.
 */
export function generateOntology(formData) {
  return requestWithRetry(() =>
    service({
      url: '/api/graph/ontology/generate',
      method: 'post',
      data: formData,
      transformRequest: [
        (data, headers) => {
          if (typeof FormData !== 'undefined' && data instanceof FormData) {
            headers.delete('Content-Type')
          }
          return data
        },
        ...defaultTransformRequest(),
      ],
    })
  )
}

/**
 * Build graph from project.
 * @param {Object} data - e.g. { project_id, graph_name, ... }
 */
export function buildGraph(data) {
  return requestWithRetry(() =>
    service({
      url: '/api/graph/build',
      method: 'post',
      data
    })
  )
}

/**
 * Poll async task status.
 * @param {string} taskId
 */
export function getTaskStatus(taskId) {
  return service({
    url: `/api/graph/task/${taskId}`,
    method: 'get'
  })
}

/**
 * Fetch graph payload for visualization.
 * @param {string} graphId
 */
export function getGraphData(graphId) {
  return service({
    url: `/api/graph/data/${graphId}`,
    method: 'get'
  })
}

/**
 * Fetch project metadata.
 * @param {string} projectId
 */
export function getProject(projectId) {
  return service({
    url: `/api/graph/project/${projectId}`,
    method: 'get'
  })
}
